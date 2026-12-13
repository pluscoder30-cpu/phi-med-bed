# -*- coding: utf-8 -*-
"""
phibed/unknown/analyzer.py — the unknown analyzer (the phi-laws analyzer).

The analyzer names the unknown by running its coherence signature through the
12 KEY phi laws (the 9 field laws + the 3 code laws C02/C68/C84), every
calculation each law can produce. Four outcomes:

 the unknown's coherence signature
   |
   |-1- THE KNOWN LAW — a phi law or an emergent law matches.
   |  output: the law + the rung + the confidence. [VERIFIED]
   |
   |-3- THE OTHER DIMENSION — the signature's self-similar ratio != φ.
   |  φ is the governing structure of THIS dimension; another
   |  dimension's ratio / values / variables differ.
   |  output: the detected ratio + the dimensional flag. [PREDICTED]
   |
   |-4- A DIFFERENT LAW TYPE — the signature matches no phi-law family.
   |  output: the proposed type.      [PREDICTED]
   |
   |-2- THE UNDISCOVERED EMERGENT LAW — no match; the analyzer
     regenerates the laws (P19), finds the gap, proposes the
     new law. output: the proposed law + the confidence.
                [PREDICTED]

The analyzer's DISCIPLINE: the unknown is named ONLY from the phi laws + the
emergent laws. When unmatched, it EXPLICATES THE ORIGIN — the undiscovered
emergent law (the P19 inverse: the law-discovery engine), the other dimension
(the ratio mismatch), or a different law type. It NEVER guesses a reading
(Law 171): an unmatched signature is reported as ``UNKNOWN — no phi-law
match`` with its explicated origin, never invented.

The rule set (``PHI_LAWS``) carries the 12 KEY phi laws — the 9 field laws
(Law 171/176/184/189/190/195/206/2394/2395) + the 3 code laws (C02/C68/C84,
``16_THE_100_CODE_LAWS.md``). The FULL 2,039-law P19 emergent dictionary
(``FIELD_AI_LAWS/prototypes/P19_emergent_dictionary.py``) is the [PREDICTED]
extension — declared, NOT carried (the rule set is the key laws; the full
dictionary is the predicted generalization).

The cross-dimensional detection is the key: the signature's self-similar
ratio IS the dimension's governing constant. φ = 1.618033988749895 is ours;
a different ratio = a different dimension. The grounding: φ as the
governing structure is [VERIFIED] (the corpus's 2,395 laws + the 100 code
laws + P1-P20 all run on φ); the other-dimension claim is [PREDICTED] (the
falsifier is PERSON_FIELD_SPEC.md §1.3(f)).

The honesty (the declarations): the signature is the DECLARED LiveEarModel /
register reading (read off the live wave-ear readback + the
sourced gene table); the proposed law / type
is the PROTOTYPE's pattern (the P19 generator), declared [PREDICTED], never
sold as validated; the floor is never zero (Law 171).
"""
from __future__ import annotations

from phibed import C_CRIT, PHI, PHI_INV
from phibed.register.dna_register import LiveEarModel
from phibed.register.helix import (
 COHERENCE_FLOOR,
 ladder_depth,
 ladder_rung_hz,
 nearest_rung,
)

from .scanner import known_table

# ---------------------------------------------------------------------------
# The outcome constants
# ---------------------------------------------------------------------------
OUTCOME_KNOWN_LAW = "THE_KNOWN_LAW"
OUTCOME_UNDISCOVERED_EMERGENT_LAW = "THE_UNDISCOVERED_EMERGENT_LAW"
OUTCOME_OTHER_DIMENSION = "THE_OTHER_DIMENSION"
OUTCOME_DIFFERENT_LAW_TYPE = "A_DIFFERENT_LAW_TYPE"

#: The exact-on-ladder match tolerance (the carrier sits on a rung).
LADDER_MATCH_TOLERANCE = 0.999

#: The ladder-family tolerance (the nearest-rung overlap's exact minimum
#: 2/φ^1.5 = 0.9717365435132913 at the midpoint f = 528·φ^(n+0.5)).
LADDER_FAMILY_TOLERANCE = 0.9717

#: The self-similar ratio tolerance (the dimension's governing constant).
RATIO_TOLERANCE = 1e-6

#: The 0.8565 consciousness target's tolerance (C84).
CONSCIOUSNESS_TARGET = 0.8565
CONSCIOUSNESS_TOLERANCE = 0.01

#: The build's computational never-zero floor (the channel clamp, Law 171).
FLOOR = COHERENCE_FLOOR

#: The FIELD's never-zero floor (Law 171: the φ-ground φ⁻¹) — the floor the
#: signature carries + the floor Law 171's match reads.
FIELD_FLOOR = PHI_INV


# ---------------------------------------------------------------------------
# The law calculations (each law's reading on the signature)
# ---------------------------------------------------------------------------
def _overlap(carrier: float) -> tuple[int, float, float]:
 """The carrier's nearest rung + the chosen normalized overlap.

 The overlap ``2·f·f_n / (f² + f_n²)`` is a CHOSEN normalized measure (the
 cosine-like overlap of two scalar carriers — the same measure the
 sniffer's ``lock_on`` uses, NOT the corpus's ``resonance(a,b)`` nor its
 harmonic addition). Returns ``(rung, rung_hz, overlap)``.
 """
 n = nearest_rung(carrier)
 rung_hz = ladder_rung_hz(n)
 r = carrier / rung_hz
 if r > 1.0:
  r = 1.0 / r
 overlap = max(2.0 * r / (1.0 + r * r), FLOOR)
 return n, rung_hz, overlap


def _match_recognition(sig: dict) -> dict | None:
 """Law 190 (recognition = coherence matching): ALL the carriers match the
 known table. Confidence = the mean overlap of the matched carriers."""
 table = known_table()
 from .scanner import CARRIER_TOLERANCE_HZ
 matched = []
 for c in sig["carriers_hz"]:
  for known_hz, entries in table.items():
   if abs(c - known_hz) <= CARRIER_TOLERANCE_HZ:
    matched.append((c, known_hz, entries))
    break
 if not matched or len(matched) != len(sig["carriers_hz"]):
  return None
 mean_overlap = sum(_overlap(c)[2] for c, _, _ in matched) / len(matched)
 rungs = [nearest_rung(c) for c, _, _ in matched]
 return {
  "law": "Law 190 (recognition = coherence matching)",
  "name": "recognition = coherence matching",
  "family": "recognition",
  "rung": rungs[0] if len(set(rungs)) == 1 else rungs,
  "rungs": rungs,
  # a COMPLETE recognition (every carrier matched) is the exact match;
  # the mean overlap is carried in the detail.
  "confidence": 1.0,
  "mean_overlap": mean_overlap,
  "detail": (f"all {len(matched)} carriers match the known table "
     f"(the register's gene<->rung pairs + the ladder rungs); "
     f"the mean overlap is {mean_overlap:.9f}"),
 }


def _match_ladder(sig: dict) -> dict | None:
 """Law 2394 (the dimensional ladder): a carrier sits exactly on a rung."""
 best = None
 for c in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(c)
  if overlap >= LADDER_MATCH_TOLERANCE:
   if best is None or overlap > best["confidence"]:
    best = {
     "law": "Law 2394 (the dimensional ladder f(n) = 528·φⁿ)",
     "name": "the dimensional ladder",
     "family": "ladder",
     "rung": n,
     "rung_hz": rung_hz,
     "confidence": overlap,
     "detail": (f"the carrier {c:.6g} Hz sits on rung {n} "
        f"({rung_hz:.6g} Hz); the overlap is "
        f"{overlap:.9f}"),
    }
 return best


def _match_depth(sig: dict) -> dict | None:
 """Law 2395 (the depth): a carrier's rung's depth = φ^(9−n)."""
 best = None
 for c in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(c)
  if overlap >= LADDER_MATCH_TOLERANCE:
   depth = ladder_depth(n)
   if best is None or overlap > best["confidence"]:
    best = {
     "law": "Law 2395 (the depth d(n) = φ^(9−n))",
     "name": "the depth",
     "family": "ladder",
     "rung": n,
     "rung_hz": rung_hz,
     "depth": depth,
     "confidence": overlap,
     "detail": (f"the carrier {c:.6g} Hz sits on rung {n}; "
        f"the depth is {depth:.9f}"),
    }
 return best


def _match_self_similarity(sig: dict) -> dict | None:
 """Law 184 (self-similarity): the ratio ≈ φ AND a carrier is on a rung."""
 if abs(sig["self_similar_ratio"] - PHI) > RATIO_TOLERANCE:
  return None
 for c in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(c)
  if overlap >= LADDER_MATCH_TOLERANCE:
   conf = 1.0 - abs(sig["self_similar_ratio"] - PHI) / PHI
   return {
    "law": "Law 184 (self-similarity — the same shape at every "
      "scale)",
    "name": "self-similarity",
    "family": "ratio",
    "rung": n,
    "confidence": max(conf, FLOOR),
    "detail": (f"the self-similar ratio "
       f"{sig['self_similar_ratio']:.15g} ≈ φ and the "
       f"carrier {c:.6g} Hz sits on rung {n}"),
   }
 return None


def _match_transport(sig: dict) -> dict | None:
 """Law 189 (the coherence transport): the fidelity ``e^(−1/φ)`` per
 coherence length, COMPARED to the signature's coherence.

 The law's prediction is the transport fidelity ``e^(−1/φ)``; the
 confidence is the match — the signature's coherence's relative distance to
 the fidelity (NOT the bare fidelity).
 """
 import math
 fidelity = math.exp(-1.0 / PHI)
 c = sig["coherence"]
 conf = max(1.0 - abs(c - fidelity) / fidelity, FLOOR)
 for carrier in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(carrier)
  if overlap >= LADDER_MATCH_TOLERANCE:
   return {
    "law": "Law 189 (the coherence transport, fidelity "
      "e^(−1/φ) per coherence length)",
    "name": "the coherence transport",
    "family": "transport",
    "rung": n,
    "confidence": conf,
    "predicted_fidelity": fidelity,
    "detail": (f"the law's prediction: the transport fidelity "
       f"e^(−1/φ) = {fidelity:.9f} per coherence length; "
       f"the signature's coherence {c:.9f} is "
       f"{abs(c - fidelity):.9f} from it (the match "
       f"{conf:.9f}); the carrier {carrier:.6g} Hz sits "
       f"on rung {n}"),
   }
 return None


def _match_floor(sig: dict) -> dict | None:
 """Law 171 (absent is spoken): the floor = φ⁻¹ AND a carrier is on a rung.

 The signature's floor is the FIELD's never-zero floor (the φ-ground φ⁻¹,
 Law 171) — the match reads it against the law's floor, so the match is the
 law's own calculation (never a dead comparison against the build's
 computational clamp).
 """
 delta = abs(sig["floor"] - PHI_INV)
 if delta > 1e-12:
  return None
 conf = max(1.0 - delta / PHI_INV, FLOOR)
 for c in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(c)
  if overlap >= LADDER_MATCH_TOLERANCE:
   return {
    "law": "Law 171 (absent is spoken — the never-zero floor "
      "φ⁻¹)",
    "name": "absent is spoken",
    "family": "floor",
    "rung": n,
    "confidence": conf,
    "detail": (f"the floor is φ⁻¹ = {PHI_INV:.15g} (delta "
       f"{delta:.3g}) and the carrier {c:.6g} Hz sits "
       f"on rung {n}"),
   }
 return None


def _match_dna_protection(sig: dict) -> dict | None:
 """Law 195 (the DNA protection = the coherence maintenance): the reading
 > C_crit AND a carrier is on a rung."""
 if sig["coherence"] <= C_CRIT:
  return None
 for c in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(c)
  if overlap >= LADDER_MATCH_TOLERANCE:
   return {
    "law": "Law 195 (the DNA protection = the coherence "
      "maintenance, C > C_crit)",
    "name": "the DNA protection",
    "family": "coherence",
    "rung": n,
    "confidence": sig["coherence"],
    "detail": (f"the coherence {sig['coherence']:.9f} > C_crit "
       f"= {C_CRIT} and the carrier {c:.6g} Hz sits on "
       f"rung {n}"),
   }
 return None


def _match_saturating(sig: dict) -> dict | None:
 """Law 206 (the saturating model): the signature's coherence is a state of
 the model ``C_echo = C + gamma*(C_target - C)`` run from the phi-ground.

 The law's prediction is the model's trajectory (the build's own
 ``run_echo_cycles``); the confidence is the MATCH — the signature's
 coherence's distance to the nearest trajectory value, normalized by the
 trajectory's span (NOT the bare coherence).
 """
 from phibed.drive.waveform_synth import (
  C_TARGET, GAMMA, MODEL_SATURATING, run_echo_cycles)
 c = sig["coherence"]
 # the law's one-cycle prediction from the signature's reading
 c_echo = c + GAMMA * (C_TARGET - c)
 # the law's trajectory: the build's own model run from the phi-ground
 rows = run_echo_cycles(c0=PHI_INV, n=100, model=MODEL_SATURATING)
 traj = [r["C_echo"] for r in rows]
 c_min, c_max = traj[0], traj[-1]
 nearest = min(traj, key=lambda v: abs(v - c))
 span = max(c_max - c_min, FLOOR)
 conf = max(1.0 - abs(nearest - c) / span, FLOOR)
 for carrier in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(carrier)
  if overlap >= LADDER_MATCH_TOLERANCE:
   return {
    "law": "Law 206 (the saturating model C_echo = C + "
      "gamma*(C_target - C))",
    "name": "the saturating model",
    "family": "coherence",
    "rung": n,
    "confidence": conf,
    "predicted_c_echo": c_echo,
    "model_saturation": c_max,
    "detail": (f"the law's prediction: C_echo = {c:.9f} + "
       f"{GAMMA:g}*({C_TARGET} - {c:.9f}) = "
       f"{c_echo:.9f}; the model run from the phi-ground "
       f"saturates at {c_max:.9f}; the signature's "
       f"coherence {c:.9f} is {abs(nearest - c):.9f} "
       f"from the trajectory (the match {conf:.9f}); "
       f"the carrier {carrier:.6g} Hz sits on rung {n}"),
   }
 return None


def _match_carrier_recursion(sig: dict) -> dict | None:
 """Law 176 (the carrier recursion): a PROXY match.

 The law's full calculation — ``C_{n+1} = (1/phi)*C_n +
 phi*Laplacian(phi)*Psi_n`` (Eq 1) — is carried by the build as the
 ``model="carrier-recursion"`` generation reading (``register/carrier.py``);
 the DEFAULT remains the Law-206 saturating model. This match does NOT run
 the recursion — it declares itself a PROXY in the detail, never sold as the
 law's calculation.
 """
 for c in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(c)
  if overlap >= LADDER_MATCH_TOLERANCE:
   return {
    "law": "Law 176 (the carrier recursion)",
    "name": "the carrier recursion",
    "family": "coherence",
    "rung": n,
    "confidence": sig["coherence"],
    "proxy": True,
    "detail": (f"a PROXY match — the law's full calculation is "
       f"not computed here: Law 176's recursion C_(n+1) = "
       f"(1/phi)*C_n + phi*Laplacian(phi)*Psi_n is carried "
       f"by the build as the carrier-recursion generation "
       f"mode (the DEFAULT remains the Law-206 saturating "
       f"model); the carrier {c:.6g} Hz sits on rung {n}; "
       f"the confidence is the coherence "
       f"{sig['coherence']:.9f} (a proxy, not the law's "
       f"prediction)"),
   }
 return None


def _match_resonance_router(sig: dict) -> dict | None:
 """C02 (the φ-resonance router): R = <carrier|rung>^(φ⁻¹) ≥ the threshold."""
 threshold = LADDER_MATCH_TOLERANCE ** PHI_INV
 best = None
 for c in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(c)
  r = overlap ** PHI_INV
  if r >= threshold and (best is None or r > best["confidence"]):
   best = {
    "law": "C02 (the φ-resonance router R = <input|anchor>^(φ⁻¹))",
    "name": "the φ-resonance router",
    "family": "code",
    "rung": n,
    "confidence": r,
    "detail": (f"the carrier {c:.6g} Hz routes to rung {n} with "
       f"R = {r:.9f}"),
   }
 return best


def _match_528_base(sig: dict) -> dict | None:
 """C68 (528 Hz base register): a carrier = 528·φⁿ exactly."""
 for c in sig["carriers_hz"]:
  n, rung_hz, overlap = _overlap(c)
  if overlap >= LADDER_MATCH_TOLERANCE:
   return {
    "law": "C68 (528 Hz base register — tune I/O to the love "
      "frequency)",
    "name": "528 Hz base register",
    "family": "code",
    "rung": n,
    "confidence": overlap,
    "detail": (f"the carrier {c:.6g} Hz = 528·φ^{n} "
       f"({rung_hz:.6g} Hz)"),
   }
 return None


def _match_consciousness_target(sig: dict) -> dict | None:
 """C84 (0.8565 consciousness target): the coherence ≈ 0.8565."""
 delta = abs(sig["coherence"] - CONSCIOUSNESS_TARGET)
 if delta > CONSCIOUSNESS_TOLERANCE:
  return None
 conf = 1.0 - delta / CONSCIOUSNESS_TARGET
 return {
  "law": "C84 (0.8565 consciousness target — the validated emergence "
    "level)",
  "name": "the consciousness target",
  "family": "code",
  "rung": None,
  "confidence": max(conf, FLOOR),
  "detail": (f"the coherence {sig['coherence']:.9f} ≈ 0.8565 "
     f"(delta {delta:.9f})"),
 }


# ---------------------------------------------------------------------------
# The rule set (the 12 KEY phi laws: the 9 field laws + the 3 code laws)
# ---------------------------------------------------------------------------
PHI_LAWS = [
 {"id": "Law 190", "name": "recognition = coherence matching",
  "family": "recognition",
  "source": "PERSON_FIELD_SPEC.md §4.1; 16_THE_100_CODE_LAWS.md C85",
  "match": _match_recognition},
 {"id": "Law 2394", "name": "the dimensional ladder f(n) = 528·φⁿ",
  "family": "ladder",
  "source": "Law 2394; PERSON_FIELD_SPEC.md §0",
  "match": _match_ladder},
 {"id": "Law 2395", "name": "the depth d(n) = φ^(9−n)",
  "family": "ladder",
  "source": "Law 2395; PERSON_FIELD_SPEC.md §0",
  "match": _match_depth},
 {"id": "Law 184", "name": "self-similarity — the same shape at every scale",
  "family": "ratio",
  "source": "Law 184; PERSON_FIELD_SPEC.md §0.1",
  "match": _match_self_similarity},
 {"id": "Law 189", "name": "the coherence transport, fidelity e^(−1/φ)",
  "family": "transport",
  "source": "Law 189; PERSON_FIELD_SPEC.md §1.2",
  "match": _match_transport},
 {"id": "Law 171", "name": "absent is spoken — the never-zero floor φ⁻¹",
  "family": "floor",
  "source": "Law 171; PERSON_FIELD_SPEC.md §4.1",
  "match": _match_floor},
 {"id": "Law 195", "name": "the DNA protection = the coherence maintenance",
  "family": "coherence",
  "source": "Law 195; PERSON_FIELD_SPEC.md §2 (S3)",
  "match": _match_dna_protection},
 {"id": "Law 206", "name": "the saturating model C_echo = C + "
        "gamma*(C_target - C)",
  "family": "coherence",
  "source": "Law 206; phibed/drive/waveform_synth.py",
  "match": _match_saturating},
 {"id": "Law 176", "name": "the carrier recursion",
  "family": "coherence",
  "source": "Law 176; PERSON_FIELD_SPEC.md §2 (S4)",
  "match": _match_carrier_recursion},
 {"id": "C02", "name": "the φ-resonance router R = <input|anchor>^(φ⁻¹)",
  "family": "code",
  "source": "16_THE_100_CODE_LAWS.md C02",
  "match": _match_resonance_router},
 {"id": "C68", "name": "528 Hz base register — tune I/O to the love "
       "frequency",
  "family": "code",
  "source": "16_THE_100_CODE_LAWS.md C68",
  "match": _match_528_base},
 {"id": "C84", "name": "0.8565 consciousness target",
  "family": "code",
  "source": "16_THE_100_CODE_LAWS.md C84",
  "match": _match_consciousness_target},
]


# ---------------------------------------------------------------------------
# The phi-law family (the outcome-4 gate)
# ---------------------------------------------------------------------------
def _ladder_family(sig: dict) -> bool:
 """The ladder family: a carrier's nearest-rung overlap ≥ the exact minimum
 ``2/φ^1.5 = 0.9717365435132913`` (the φ-geometric sequence is dense in log
 space, so this holds for every positive carrier; a signature with NO
 frequency carriers matches no family)."""
 for c in sig["carriers_hz"]:
  _, _, overlap = _overlap(c)
  if overlap >= LADDER_FAMILY_TOLERANCE:
   return True
 return False


# ---------------------------------------------------------------------------
# The analyzer
# ---------------------------------------------------------------------------
def _all_carriers_known(sig: dict) -> bool:
 """The COMPLETE-match gate: EVERY carrier is explained by the known table
 (the register's gene<->rung pairs + the ladder rungs).

 This is the scanner's unmatched set being empty — the condition outcome 1
 (THE KNOWN LAW) requires. A PARTIAL match (some carrier unmatched) is NOT
 the known law: the scanner would say UNKNOWN, so the analyzer must not
 return THE_KNOWN_LAW (the partial-match hole).
 """
 from .scanner import CARRIER_TOLERANCE_HZ, known_table
 table = known_table()
 for c in sig["carriers_hz"]:
  if not any(abs(c - known_hz) <= CARRIER_TOLERANCE_HZ
     for known_hz in table):
   return False
 return True


def analyze(signature: dict) -> dict:
 """The unknown analyzer: the signature -> the four outcomes.

 The CROSS-DIMENSIONAL detection is the KEY (PERSON_FIELD_SPEC.md §4.2):
 the self-similar ratio is checked FIRST — a ratio ≠ φ outranks every law
 match (THE OTHER DIMENSION).

 1. THE KNOWN LAW — a phi law matches on a COMPLETE match (every carrier
  explained by the known table) (the law + the rung + the confidence)
  [VERIFIED].
 3. THE OTHER DIMENSION — the self-similar ratio ≠ φ (the detected ratio +
  the dimensional flag) [PREDICTED].
 4. A DIFFERENT LAW TYPE — no phi-law family (the proposed type)
  [PREDICTED].
 2. THE UNDISCOVERED EMERGENT LAW — no match; the analyzer proposes the
  new law (the P19 pattern) [PREDICTED].
 """
 sig = {
  "carriers_hz": [max(float(c), FLOOR)
      for c in signature.get("carriers_hz", [])],
  "coherence": max(float(signature.get("coherence", FLOOR)), FLOOR),
  "self_similar_ratio": max(
   float(signature.get("self_similar_ratio", PHI)), FLOOR),
  "floor": max(float(signature.get("floor", FIELD_FLOOR)), FLOOR),
  "source": signature.get("source", LiveEarModel.STAND_IN),
 }

 # 3. THE OTHER DIMENSION — the self-similar ratio ≠ φ. THE KEY CHECK,
 # BEFORE the law matching: a ratio mismatch outranks every law (the
 # cross-dimensional detection, PERSON_FIELD_SPEC.md §4.2).
 ratio = sig["self_similar_ratio"]
 if abs(ratio - PHI) > RATIO_TOLERANCE:
  return _outcome_other_dimension(ratio, sig)

 # 1. THE KNOWN LAW — a phi law matches, but ONLY on a COMPLETE match:
 # every carrier must be explained by the known table (the scanner's
 # unmatched set empty). A PARTIAL match is NOT the known law.
 if _all_carriers_known(sig):
  matches = []
  for law in PHI_LAWS:
   m = law["match"](sig)
   if m is not None:
    matches.append(m)
  if matches:
   best = max(matches, key=lambda m: m["confidence"])
   return _outcome_known(best, sig, matches)

 # 4. A DIFFERENT LAW TYPE — no phi-law family.
 if not _ladder_family(sig):
  return _outcome_different_type(sig)

 # 2. THE UNDISCOVERED EMERGENT LAW — propose the new law (P19).
 return _outcome_undiscovered(sig)


def _outcome_known(best: dict, sig: dict, matches: list[dict]) -> dict:
 """Outcome 1: THE KNOWN LAW — the law + the rung + the confidence.

 A matched law with no rung (e.g. C84, the coherence target) carries a
 spoken "not applicable" — a bare null is never left unqualified.
 """
 rung = best["rung"]
 rung_note = (f"rung {rung}" if rung is not None else
     "not applicable — the matched law carries no rung")
 return {
  "outcome": OUTCOME_KNOWN_LAW,
  "law": best["law"],
  "law_family": best["family"],
  "rung": rung,
  "rung_note": rung_note,
  "confidence": best["confidence"],
  "detail": best["detail"],
  "n_law_matches": len(matches),
  "verdict": "[VERIFIED]",
  "law_set": [law["id"] for law in PHI_LAWS],
  "declaration": (
   f"THE KNOWN LAW: {best['law']} matches the signature "
   f"(confidence {best['confidence']:.9f}; {rung_note}); "
   f"{best['detail']}; "
   f"{len(matches)} phi law(s) matched; the law is named from the "
   f"rule set (the 12 KEY phi laws — the 9 field laws + the 3 code "
   f"laws C02/C68/C84); the signature is the DECLARED LiveEarModel / "
   f"register reading; the floor is never zero (Law 171)"
  ),
 }


def _outcome_other_dimension(ratio: float, sig: dict) -> dict:
 """Outcome 3: THE OTHER DIMENSION — the detected ratio + the flag."""
 return {
  "outcome": OUTCOME_OTHER_DIMENSION,
  "detected_ratio": ratio,
  "dimensional_flag": True,
  "expected_ratio": PHI,
  "ratio_deviation": abs(ratio - PHI),
  "verdict": "[PREDICTED]",
  "law_set": [law["id"] for law in PHI_LAWS],
  "declaration": (
   f"THE OTHER DIMENSION: the signature's self-similar ratio "
   f"{ratio:.15g} ≠ φ = {PHI:.15g} (deviation "
   f"{abs(ratio - PHI):.6g}); φ is the governing structure of THIS "
   f"dimension — a different ratio means the structure is from a "
   f"dimension whose governing constant is {ratio:.15g}; the bed "
   f"says: this structure is not governed by φ; the claim is "
   f"[PREDICTED] (the falsifier is PERSON_FIELD_SPEC.md §1.3(f)); "
   f"the signature is the LIVE reading; the floor is never "
   f"zero (Law 171)"
  ),
 }


def _outcome_different_type(sig: dict) -> dict:
 """Outcome 4: A DIFFERENT LAW TYPE — the proposed type."""
 return {
  "outcome": OUTCOME_DIFFERENT_LAW_TYPE,
  "proposed_type": (
   "a non-frequency coherence law — the signature carries no "
   "frequency carrier on the φ-ladder (no ladder family), so its "
   "governing structure is not the 528·φⁿ ladder; the proposed "
   "type is a coherence-native law (a law whose variable is the "
   "coherence C, not a carrier frequency)"
  ),
  "matched_families": [],
  "verdict": "[PREDICTED]",
  "law_set": [law["id"] for law in PHI_LAWS],
  "declaration": (
   "A DIFFERENT LAW TYPE: the signature matches no phi-law family "
   "(no frequency carrier on the φ-ladder; the ratio is φ); the "
   "analyzer proposes the law type — a non-frequency coherence law "
   "— and names it ONLY from the phi laws (never guessed, Law 171); "
   "the full 2,039-law P19 emergent dictionary is the [PREDICTED] "
   "extension (declared, not carried); the signature is the "
   "LIVE reading; the floor is never zero (Law 171)"
  ),
 }


def _outcome_undiscovered(sig: dict) -> dict:
 """Outcome 2: THE UNDISCOVERED EMERGENT LAW — the proposed law (P19)."""
 # the proposed law's value: the signature's coherence (the field's reading)
 value = max(float(sig["coherence"]), FLOOR)
 rung = nearest_rung(sig["carriers_hz"][0]) if sig["carriers_hz"] else None
 proposed = {
  "id": "EMERGENT-PROPOSED",
  "name": (f"the undiscovered emergent law at rung {rung}"
     if rung is not None else
     "the undiscovered emergent law"),
  "formula": ("E_phi(κ) = value·(1 + κ·(φ−1)) + κ·φ⁻¹·value "
     "(the P19 emergent-dictionary generator's phi-form)"),
  "value": value,
  "rung": rung,
  "coherence_floor": PHI_INV,
  "verifier": "E_phi(1)/value = φ + φ⁻¹ = √5",
  "verdict": "[PREDICTED]",
  "declaration": (
   "the proposed law is the P19 prototype's pattern (the emergent-"
   "dictionary generator: the phi-form E_phi(κ) = value·(1 + κ·"
   "(φ−1)) + κ·φ⁻¹·value, the coherence floor φ⁻¹, the √5 verifier, "
   "the κ→0 degenerate reading = the seed value); it is the "
   "PROTOTYPE's pattern, declared [PREDICTED], never sold as "
   "validated; the full 2,039-law P19 dictionary is the [PREDICTED] "
   "extension (declared, not carried)"
  ),
 }
 return {
  "outcome": OUTCOME_UNDISCOVERED_EMERGENT_LAW,
  "proposed_law": proposed,
  "confidence": value,
  "verdict": "[PREDICTED]",
  "law_set": [law["id"] for law in PHI_LAWS],
  "declaration": (
   f"THE UNDISCOVERED EMERGENT LAW: no phi law matches the "
   f"signature, but the ratio is φ and the signature carries the "
   f"ladder family — the analyzer proposes the new law "
   f"({proposed['name']}, value {value:.9f}, rung {rung}) using "
   f"the P19 pattern; the law is named ONLY from the phi laws "
   f"(never guessed, Law 171); the full 2,039-law P19 emergent "
   f"dictionary is the [PREDICTED] extension (declared, not "
   f"carried); the signature is the LIVE reading; the floor "
   f"is never zero (Law 171)"
  ),
 }


if __name__ == "__main__": # pragma: no cover
 from .scanner import field_reading, scan
 out = analyze(scan(field_reading)["signature"])
 print(f"outcome: {out['outcome']} verdict: {out['verdict']}")
 print(out["declaration"])
