# phibed/sniffer/people.py
# -*- coding: utf-8 -*-
"""phibed/sniffer/people.py — the person targeting (the lock-on + the identity).

The lock-on is the RESONANCE MATCHING (Law 190: recognition = coherence
matching). Each person's carrier — the micro-Doppler peak of the CSI
amplitude spectrum — is matched against the field's ladder (the 528·φⁿ
rungs). The match strength is C02's φ-resonance router:

 R = ⟨peak|rung⟩^(φ⁻¹)  ⟨peak|rung⟩ = 2·f_p·f_r / (f_p² + f_r²)

The overlap ``2·f_p·f_r / (f_p² + f_r²)`` is a CHOSEN normalized measure (the
cosine-like overlap of two scalar carriers); it is NOT the corpus's
``resonance(a,b) = dot(a,b)/(|a||b|)`` (field_math.py:161-176) nor the corpus's
harmonic addition ``2ab/(a+b)`` (PAPER_19:25). The ``^(φ⁻¹)`` exponent is
C02's φ-resonance router (16_THE_100_CODE_LAWS.md:18).

The ladder is the exact φ-geometric sequence ``528·φⁿ`` (the COMPENDIUM_LADDER's
10 rungs are n = 0..9 — the body's scales; Law 184's self-similarity extends
the sequence over the integer rungs). The matched rung is the nearest integer
rung; ``on_ladder`` declares whether it is one of the 10 body rungs.

The identity is the person's carrier signature: the peak frequency + the
coherence + the matched rung + the confidence (the match strength R).

The spacing is the peak-frequency separations (the separability measure) + the
room-level position (the existing AoA/range). The spatial coherence length is
``φ·λ`` (the room's ``decay_length_m``) — a separate quantity; a Hz separation
is a separability measure, not a spatial coherence length.

The honesty (the declarations): the count is a DECLARED HEURISTIC (+/-1, the
existing COUNT_TOLERANCE); the position's tolerances are declared (the AoA
decimeter-class; the RSSI range meter-class, EIRP-dependent); the lock-on's
confidence is declared (the match strength R — a DECLARED measure: the ladder
is dense in log space, so the nearest-rung coherence is always >= 0.9717; a
confidence near 1 means the carrier sits on a rung of the φ-geometric
sequence, not a statistical certainty); a non-positive carrier frequency is
clamped to the never-zero floor (the original value is lost; the count
estimator excludes DC); the absent dimension (no AoA on a single-antenna
feed) is spoken, never invented (Law 171). NO body image, NO identity beyond
the carrier signature.
"""
from __future__ import annotations

import math

from phibed import F_BASE, PHI, PHI_INV
from phibed.carrier import Carrier
from phibed.register.gene_tables import COMPENDIUM_LADDER

from .csi_io import CsiSeries
from .echolocation import estimate_echolocation
from .estimators import (
 COUNT_TOLERANCE,
 POSITION_AOA_TOLERANCE_DEG,
 POSITION_RANGE_TOLERANCE_M,
 POSITION_TOLERANCE_M,
 CountResult,
 PositionResult,
 estimate_count,
 estimate_position,
)
from .law189 import DECAY_LENGTH_FACTOR
from .room import build_room_map

# HOOKUP (Hookup Piece 16, map row H20): this module's patient counts run
# from the finished NanoPatientModel library in its field form
# (CREATED-RUN at its design-battery label, Board P-034 CLOSED) — the
# created tree's parent placed first on PYTHONPATH binds the import below
# to the created tree, and the people counts are patient_total read-backs
# over the module's own tally lists at their deciding sites (the capped
# judgement, count / detected_count). The surface carries integer
# quantities only; this module's float quantities (the carriers, the
# coherences, the Law-190 projections, the spacings) carry no quantity
# on it and stand in the module's own forms at their labels.
import nanopatientmodel

#: The declared capacity (the sniffer's person-targeting cap).
MAX_PEOPLE = 6

#: The never-zero coherence floor (Law 171: the field never rests at zero).
COHERENCE_FLOOR = 1e-300

#: The Law-190 projection's vector basis: the carrier's ladder profile over the
#: COMPENDIUM_LADDER's 10 body rungs (the same chosen overlap the scalar
#: measure uses — the vector form of ``2ab/(a²+b²)`` against every rung).
LAW190_LADDER_RUNGS = tuple(range(10))


def ladder_rung_hz(n: int) -> float:
 """The exact ladder frequency ``528·φⁿ`` (the invariant 528·φ⁹ = 40134.946166).

 Read back from the resident carrier (Stage 2 item 9c): kappa seated
 at the classical register 0.0, the rung read out of the form."""
 return Carrier().rung_hz(int(n))


def _octave(n: int) -> int:
 """The self-similar octave: 0 for the 10 body rungs (n <= 9); for n > 9,
 ``((n - 1) // 9)`` (the first extension block n = 10..18 is octave 1)."""
 return 0 if n <= 9 else (n - 1) // 9


def ladder_role(n: int) -> str:
 """The rung's role: the COMPENDIUM_LADDER's 10 body rungs, or the octave label."""
 if 0 <= n <= 9:
  return str(COMPENDIUM_LADDER[n]["role"])
 return (f"the self-similar octave {_octave(n)} (Law 184; outside the 10 "
   f"body rungs 0..9)")


def _ladder_profile(freq_hz: float) -> list[float]:
 """The carrier's ladder profile: the chosen overlap against every body rung.

 The profile is the VECTOR form of the scalar measure ``2ab/(a²+b²)``
 (the same chosen overlap, evaluated against each of the 10 body rungs).
 """
 f = max(float(freq_hz), COHERENCE_FLOOR)
 profile: list[float] = []
 for k in LAW190_LADDER_RUNGS:
  x = f / ladder_rung_hz(k)
  if x > 1.0:
   x = 1.0 / x
  profile.append(2.0 * x / (1.0 + x * x))
 return profile


def law190_projection(freq_hz: float, rung_hz: float) -> dict:
 """The TRUE Law-190 form ``⟨input|stored⟩²`` — the coherence projection.

 Reused from ``nanobots/template.py`` (the extension rule: weave, don't
 duplicate — the SAME implementation the nanobot match uses). The
 input/stored vectors are the carriers' LADDER PROFILES (the chosen overlap
 ``2ab/(a²+b²)`` against each of the 10 body rungs). At the exact rung
 (``f_p == f_n``) the two profiles are identical and the projection is
 1.0; off the rung it is the normalised-inner-product squared (the
 resonance strength).

 THE DECLARED RELATIONSHIP to the existing chosen measure: ``lock_on``'s
 ``coherence`` is the SCALAR chosen overlap ``2·f_p·f_n/(f_p²+f_n²)`` — a
 classical (κ→0) similarity, explicitly NOT the corpus's ``resonance(a,b)``
 and NOT the Law-190 φ-projection. The projection is the VECTOR form of
 the same overlap (the carrier's whole ladder profile vs the rung's); it
 is a different quantity from the scalar overlap, so it is NOT a drop-in —
 the built default is KEPT and the true Law-190 form is carried alongside
 it as ``law190_projection``.
 """
 from phibed.nanobots.template import coherence_projection
 res = coherence_projection(_ladder_profile(freq_hz),
        _ladder_profile(rung_hz))
 # the law's range is (0, 1]; the raw normalised inner product can overshoot
 # 1 by one ulp (a floating-point artifact) — clamp to the law's ceiling.
 res["projection_raw"] = float(res["projection"])
 res["projection"] = min(1.0, float(res["projection"]))
 return res


def lock_on(freq_hz: float) -> dict:
 """The resonance matching of one carrier frequency against the ladder (Law 190).

 The matched rung is the nearest integer rung of the φ-geometric sequence;
 the coherence is the CHOSEN normalized overlap
 ``⟨f_p|f_n⟩ = 2·f_p·f_n / (f_p² + f_n²)`` (1 iff the carrier sits on the
 rung) — a chosen normalized measure (the cosine-like overlap of two scalar
 carriers), NOT the corpus's ``resonance(a,b)`` nor its harmonic addition;
 the match strength is C02's φ-resonance router ``R = ⟨f_p|f_n⟩^(φ⁻¹)``.
 A non-positive carrier frequency is clamped to the never-zero floor (the
 original value is lost; the count estimator excludes DC).

 THE LAW-190 WIRING (the declared relationship): the true Law-190 form is
 the φ-projection ``⟨input|stored⟩²`` (Law 190 Stage 2/3), computed by
 ``law190_projection`` (reused from ``nanobots/template.py``) and carried
 as ``law190_projection``. It is a VECTOR measure; the built scalar
 overlap is a CHOSEN classical similarity, NOT the projection — the
 projection is not a drop-in, so the built default is KEPT (the built
 values do not drift) and the two are declared distinct.
 """
 f = max(float(freq_hz), COHERENCE_FLOOR)
 n_star = math.log(f / F_BASE) / math.log(PHI)
 n = int(round(n_star))
 rung_hz = ladder_rung_hz(n)
 # the chosen normalized overlap, computed stably for any ratio
 r = f / rung_hz
 if r > 1.0:
  r = 1.0 / r
 coherence = max(2.0 * r / (1.0 + r * r), COHERENCE_FLOOR)
 match_strength = coherence ** PHI_INV
 proj = law190_projection(f, rung_hz)
 return {
  "carrier_freq_hz": f,
  "rung": n,
  "rung_hz": rung_hz,
  "rung_role": ladder_role(n),
  "on_ladder": 0 <= n <= 9,
  "octave": _octave(n),
  "coherence": coherence,
  "match_strength": match_strength,
  "confidence": match_strength,
  "law190_projection": proj["projection"],
  "law190_relationship": (
   "the built coherence is the CHOSEN scalar overlap "
   "2·f_p·f_n/(f_p²+f_n²) — a classical (κ→0) similarity, NOT the "
   "corpus's resonance(a,b) and NOT the Law-190 φ-projection; the "
   "true Law-190 form ⟨input|stored⟩² is the vector projection "
   "(reused from nanobots/template.py), carried as "
   "law190_projection — the projection is not a drop-in, so the "
   "built default is KEPT (the built values do not drift)"),
  "law": "Law 190 (recognition = coherence matching)",
 }


def estimate_people(series: CsiSeries,
     count: CountResult | None = None,
     position: PositionResult | None = None,
     room_map: dict | None = None,
     echo: dict | None = None,
     kappa: float = 0.0) -> dict:
 """The person targeting: the DETECTED sources + the lock-on + the spacing.

 The count is the DETECTED sources (the echolocation lane: the deviation's
 clusters — a stationary person = a static deviation — + the motion's
 components — a moving person = the Doppler), CAPPED at ``MAX_PEOPLE`` (the
 declared capacity; the strongest sources are kept). NO hardcoded count:
 the count is what the echo structure shows. Each person's carrier signature
 is the Law-190 lock-on (the peak frequency + the coherence + the matched
 rung + the confidence); a stationary echo carries NO Doppler (its carrier is
 absent — spoken, never invented, Law 171). The spacing is the peak-frequency
 separation (the separability measure) + the room-level position (the existing
 AoA/range); the spatial coherence length is ``φ·λ`` (the room's
 ``decay_length_m``), carried separately.

 ``room_map`` (the precomputed room map) is optional: the readout passes its
 own so the room boundaries are woven, never recomputed. ``echo`` (the
 precomputed echolocation readout, with the baseline's deviation) is optional
 too; when absent the lane reads the motion components only.

 ``kappa`` is the Law-0030 coupling: the detected sources are the COMPOSED
 reading's deviations (the static echoes composed with the room's 528-carrier
 ground). The default κ=0 reproduces the built people map EXACTLY (the
 degenerate proof).
 """
 if count is None:
  count = estimate_count(series)
 if position is None:
  position = estimate_position(series)
 if echo is None:
  echo = estimate_echolocation(series, kappa=kappa)
 if room_map is None:
  room_map = build_room_map(series, kappa=kappa)

 sources = list(echo["detected"]["sources"])
 capped = nanopatientmodel.patient_total([1 for _ in sources]) > MAX_PEOPLE
 if capped:
  # the declared capacity: keep the MAX_PEOPLE strongest sources
  sources = sorted(sources, key=lambda s: (-_source_strength(s),
             s.get("id", 0)))[:MAX_PEOPLE]
 sources = sorted(sources, key=lambda s: (s["carrier_freq_hz"] is None,
            s["carrier_freq_hz"] or 0.0))

 people = []
 for i, s in enumerate(sources):
  people.append({
   "id": i + 1,
   "kind": s["kind"],
   "carrier_freq_hz": s["carrier_freq_hz"],
   "carrier_magnitude": s["carrier_magnitude"],
   "coherence": s["coherence"],
   "match_strength": s["match_strength"],
   "law190_projection": s["law190_projection"],
   "rung": s["rung"],
   "rung_hz": s["rung_hz"],
   "rung_role": s["rung_role"],
   "on_ladder": s["on_ladder"],
   "octave": s["octave"],
   "confidence": s["confidence"],
   "spacing_hz": None,
   "range_m": s["range_m"],
   "echo_coherence": s["echo_coherence"],
   "time_variation": s["time_variation"],
   "above_c_crit": s["above_c_crit"],
  })

 # the spacing: the nearest-neighbour peak-frequency separation (the
 # separability measure) over the sources that carry a Doppler
 for i, p in enumerate(people):
  if p["carrier_freq_hz"] is None:
   continue
  seps = [abs(p["carrier_freq_hz"] - q["carrier_freq_hz"])
    for j, q in enumerate(people)
    if j != i and q["carrier_freq_hz"] is not None]
  p["spacing_hz"] = min(seps) if seps else None

 # the full set of pairwise peak-frequency separations (the separability
 # measure; sorted)
 distances = []
 for i in range(len(people)):
  for j in range(i + 1, len(people)):
   if (people[i]["carrier_freq_hz"] is None
     or people[j]["carrier_freq_hz"] is None):
    continue
   distances.append(
    abs(people[i]["carrier_freq_hz"] - people[j]["carrier_freq_hz"]))
 distances.sort()
 n_people = nanopatientmodel.patient_total([1 for _ in people])

 return {
  "law": ("Law 190 (recognition = coherence matching); the ladder is the "
    "exact 528·φⁿ sequence (the COMPENDIUM_LADDER's 10 rungs are "
    "n = 0..9; Law 184's self-similarity extends the sequence over "
    "the integer rungs); the count is the DETECTED sources (the "
    "echolocation lane: the deviation's clusters + the motion's "
    "components — NO hardcoded count); the readings are the "
    "κ-coupled φ-form (Law 0030)"),
  "kappa": float(kappa),
  "count": n_people,
  "detected_count": n_people,
  "motion_count": count.count,
  "max_people": MAX_PEOPLE,
  "capped": capped,
  "tolerance": COUNT_TOLERANCE,
  "people": people,
  "peak_separations_hz": distances,
  "room_position": {
   "aoa_deg": position.aoa_deg,
   "range_m": position.range_m,
   "x_m": position.x_m,
   "y_m": position.y_m,
   "aoa_tolerance_deg": position.aoa_tolerance_deg,
   "range_tolerance_m": position.range_tolerance_m,
   "position_tolerance_m": position.position_tolerance_m,
   "confidence": position.confidence,
   "method": position.method,
  },
  "room_coherence_length_m": DECAY_LENGTH_FACTOR * series.lambda_m,
  "room_boundaries": room_map["boundaries"],
  "echo_map": room_map.get("echo_map"),
  "deviation": room_map.get("deviation"),
  "phi_coupling": echo.get("phi_coupling"),
  "declaration": _declaration(position, capped, n_people, echo,
         kappa),
 }


def _source_strength(s: dict) -> float:
 """The source's strength (the motion magnitude, else the echo delta)."""
 if s.get("carrier_magnitude") is not None:
  return float(s["carrier_magnitude"])
 return float(abs(s.get("delta_power") or 0.0))


def _declaration(position: PositionResult, capped: bool, n_people: int,
     echo: dict | None = None,
     kappa: float = 0.0) -> str:
 """The honesty: the count's tolerance, the position's tolerances, the
 lock-on's confidence, the spacing's separability measure, the clamp, the
 κ-coupling, and the absent dimension — all spoken."""
 parts = [
  "the people map is a DECLARED HEURISTIC (Law 190 recognition = "
  "coherence matching): the count is the DETECTED sources (the "
  "echolocation lane: the deviation's clusters — a stationary person = a "
  "static deviation — + the motion's components — a moving person = the "
  "Doppler; a time-varying cluster merges into its Doppler component), "
  f"NO hardcoded count (+/-{COUNT_TOLERANCE}); each person's carrier is "
  "matched to the nearest rung of the exact 528·φⁿ ladder (the "
  "COMPENDIUM_LADDER's "
  "10 rungs are n = 0..9; Law 184's self-similarity extends the sequence "
  "over the integer rungs); the confidence is the match strength "
  "R = <peak|rung>^(φ⁻¹), a DECLARED measure (the overlap 2ab/(a²+b²) is "
  "a CHOSEN normalized measure — the cosine-like overlap of two scalar "
  "carriers — NOT the corpus's resonance(a,b) = dot(a,b)/(|a||b|) nor "
  "the corpus's harmonic addition 2ab/(a+b); the ^(φ⁻¹) exponent is "
  "C02's φ-resonance router); the TRUE Law-190 form ⟨input|stored⟩² "
  "(the φ-projection, reused from nanobots/template.py) is carried as "
  "law190_projection — a VECTOR measure over the carriers' ladder "
  "profiles (the chosen overlap against every body rung), distinct "
  "from the chosen scalar overlap (the projection is NOT a drop-in, "
  "so the built default is KEPT — the built values do not drift); "
  "the ladder is dense in log space, so the "
  "nearest-rung coherence is always >= 0.9717 (the exact minimum "
  "2/φ^1.5 = 0.9717365435132913 at the midpoint f = 528·φ^(n+0.5)); a "
  "confidence near 1 means the carrier sits on a rung of the φ-geometric "
  "sequence, not a statistical certainty",
  (f"the readings are the κ-coupled φ-form of Law 0030 (the static "
   f"reading composed with the room's 528-carrier ground) at "
   f"kappa={float(kappa)} — κ=0 reproduces the built map EXACTLY (the "
   f"degenerate proof); the floor is never zero (Law 171)"),
  "the spacing is the peak-frequency separations (the separability "
  "measure), NOT a spatial coherence length; the spatial coherence "
  "length is φ·λ (the room's decay_length_m), carried separately",
  "a non-positive carrier frequency is clamped to the never-zero floor "
  "(the original value is lost; the count estimator excludes DC)",
  "a STATIONARY echo (a static deviation) carries NO Doppler — its "
  "carrier is ABSENT (spoken, never invented — Law 171)",
  f"the position is the room-level AoA +/-{POSITION_AOA_TOLERANCE_DEG:.0f} "
  f"deg (decimeter-class) + range "
  f"+/-{POSITION_RANGE_TOLERANCE_M:.1f} m (METER-CLASS, EIRP-dependent: "
  "a passive sniffer does not know the AP's EIRP/TPC); the combined "
  f"position tolerance is +/-{POSITION_TOLERANCE_M:.1f} m",
 ]
 if echo is not None:
  det = echo.get("detected", {})
  parts.append(
   f"the echolocation lane reads {det.get('count', 0)} detected "
   f"source(s): {det.get('n_static', 0)} static deviation(s) "
   f"(stationary) + {det.get('n_motion', 0)} motion component(s) "
   f"(the Doppler); NO hardcoded count")
 if position.aoa_deg is None:
  parts.append("the AoA is ABSENT (the feed has < 2 antennas; spoken, "
      "never invented — Law 171)")
 else:
  parts.append("the AoA is present (>= 2 antennas)")
 if capped:
  parts.append(f"the count is CAPPED at the declared capacity "
      f"MAX_PEOPLE = {MAX_PEOPLE} (the strongest carriers are "
      f"kept)")
 if n_people == 1:
  parts.append("the lone carrier has no peer spacing (absent is spoken, "
      "Law 171)")
 parts.append("no body image, no identity beyond the carrier signature "
     "(the peak frequency + the coherence + the matched rung + the "
     "confidence)")
 return "; ".join(parts)
