# -*- coding: utf-8 -*-
"""phibed/nanobots/person.py — the ROOM person (the live carrier -> the DBW).

The nanobot mission runs on a ``person`` dict (``seed.generate``'s output: the
DBW's per-rung digits 1-9 + the exact ladder readings). The room's live Wi-Fi
capture registers a person by the Law-190 lock-on: the carrier frequency (the
micro-Doppler peak) + the matched rung + the coherence. The room's carrier is
a MOTION frequency (sub-water, rung < 0), NOT one of the body's 10 ladder rungs;
the RSSI lane cannot read the person's per-rung DBW digits.

THE DECLARED MAPPING (this module's whole content, spoken in the readout):

 the room's live carrier frequency -> the DBW carrier digit
  (the DBW codec's inverse: f = 528·phi^(d-1) -> d = round(log(f/528)/log(phi)) + 1,
   clamped 1..9, no zero; a sub-water carrier clamps to the floor digit 1);
 the room person's DBW = the MODEL person's DBW with the CARRIER RUNG's digit
  (rung 0, the carrier anchor) set to the room's carrier digit. The
  deeper rungs' digits are the model's (the LIVE reading — the RSSI
  lane does not read them).

The mapping is DELIBERATE: the room's carrier is the one REAL per-person
reading the live capture carries; the rest of the DBW is the build's declared
reading (SIMS §6 item 7 / B4). The equivalence the run reports is at the
STRUCTURE level: the same structures targeted + the same heal deltas, even
when the room's carrier digit differs from the model's (the splice's target
digit is a function of the field-carried reading, not of the original digit, so
the heal delta is unchanged when the original digit is below the splice digit).

The honesty: the carrier digit is the DBW codec's inverse (a CHOSEN linear
normalisation of the person's per-rung state);
the floor is never zero (Law 171); the room person carries the model's
person_id + the room's carrier, and a CONTENT hash of its own.
"""
from __future__ import annotations

import hashlib
import math

from phibed import C_CRIT, F_BASE, PHI
from phibed.carrier import Carrier
from phibed.qclock import DEFAULT_KAPPA, q_multiplier


def _q_multiplier_via_carrier(kappa: float) -> float:
    """Law 250's q_multiplier, read back from the resident carrier
    (Stage 2 item 9c): kappa seated in the form, the multiplier read
    back out of it — no plain-value shadow decides beside the form."""
    carrier = Carrier()
    carrier.seat_kappa(float(kappa))
    return carrier.q_multiplier()
from phibed.register.helix import (
 COHERENCE_FLOOR,
 dbw_digit_carrier,
 ladder_depth,
 ladder_rung_hz,
)
from phibed.register.seed import N_RUNGS, atomic_rung_of, octave_of_rung

#: The carrier anchor's rung (the COMPENDIUM_LADDER's rung 0).
CARRIER_RUNG = 0


def carrier_to_digit(carrier_hz: float) -> int:
 """The DBW codec's inverse: ``f = 528·phi^(d-1)`` -> ``d`` (1-9, no zero).

 A carrier below the codec's floor (528 Hz) clamps to the floor digit 1 —
 the live motion carrier (sub-water, < 2 Hz) always reads 1. The clamp is
 the DBW codec's declared floor (no zero, Law 171); the original value is
 not invertible below the floor (spoken in the readout).
 """
 f = max(float(carrier_hz), COHERENCE_FLOOR)
 d = int(round(math.log(f / F_BASE) / math.log(PHI))) + 1
 return max(1, min(9, d))


def room_person(model_person: dict, carrier_hz: float,
    carrier_coherence: float | None = None,
    carrier_rung: int | None = None) -> dict:
 """Build the ROOM person: the model's DBW + the room's live carrier digit.

 The room's carrier sets the carrier anchor's digit (rung 0); the deeper
 rungs carry the model's digits (the live reading). The returned
 person is a ``seed.generate``-shaped dict (``person_id`` / ``dbw`` /
 ``atomic_digits`` / ``n_octaves`` / ``n_rungs`` / ``kappa``), so the
 nanobot mission (``mission.run_mission``) and the template
 (``template.build_template``) consume it unchanged.
 """
 d = carrier_to_digit(carrier_hz)
 dbw = [dict(r) for r in model_person["dbw"]]
 dbw[CARRIER_RUNG]["digit"] = d
 dbw[CARRIER_RUNG]["coherence"] = dbw_digit_carrier(d)
 atomic = [int(model_person["atomic_digits"][atomic_rung_of(n)])
    for n in range(N_RUNGS)]
 atomic[CARRIER_RUNG] = d
 material = "PHIBED-ROOM-PERSON-V1|{}|{:.12f}|{}".format(
  model_person["person_id"], float(carrier_hz),
  ";".join(f'{r["rung"]}:{r["digit"]}' for r in dbw))
 return {
  "person_id": "PHIBED-" + hashlib.sha256(
   material.encode("utf-8")).hexdigest()[:12].upper(),
  "source": ("ROOM (the live carrier, the DBW codec's inverse) over the "
     "MODEL's DBW (the live reading)"),
  "model_person_id": model_person["person_id"],
  "carrier_freq_hz": float(carrier_hz),
  "carrier_digit": d,
  "carrier_coherence": (None if carrier_coherence is None
        else float(carrier_coherence)),
  "carrier_rung": (None if carrier_rung is None else int(carrier_rung)),
  "n_octaves": int(model_person["n_octaves"]),
  "n_rungs": int(model_person["n_rungs"]),
  "atomic_digits": atomic,
  "dbw": dbw,
  "kappa": float(model_person.get("kappa", DEFAULT_KAPPA)),
  "q_multiplier": _q_multiplier_via_carrier(float(model_person.get(
               "kappa", DEFAULT_KAPPA))),
  "law": ("the DBW codec (f = 528·phi^(d-1); digits 1-9, no zero, Law "
    "171); Law 190 (the carrier's lock-on); the declared mapping "
    "(the room's carrier -> the carrier rung's digit; the deeper "
    "DBW is the model's reading)"),
  "declaration": _declaration(),
 }


def healed_person(person: dict, mission: dict) -> dict:
 """The person after the mission: the DBW's targeted rungs carry the healed
 digits (the re-read's input). A refused mission is carried unchanged."""
 if mission.get("refused"):
  return {**person, "dbw": [dict(r) for r in person["dbw"]],
    "atomic_digits": [int(d) for d in person["atomic_digits"]]}
 dbw = [dict(r) for r in person["dbw"]]
 atomic = [int(d) for d in person["atomic_digits"]]
 for row in mission["structures"]:
  n = int(row["rung"])
  dbw[n]["digit"] = int(row["healed_digit"])
  dbw[n]["coherence"] = dbw_digit_carrier(int(row["healed_digit"]))
  if n < N_RUNGS:
   atomic[n] = int(row["healed_digit"])
 return {**person, "dbw": dbw, "atomic_digits": atomic}


def equivalence(room_mission: dict, model_mission: dict) -> dict:
 """The room-run vs the model-run: the targeted rungs + the heal deltas.

 The equivalence is at the STRUCTURE level: the same structures targeted +
 the same heal deltas. A missing room mission (the room registered no
 person) is carried as ``ok=False`` with the reason spoken (Law 171).
 """
 if room_mission.get("refused"):
  return {
   "ok": False,
   "refused": True,
   "reason": room_mission.get("refusal_reason",
          "the room mission is refused"),
   "targeted_match": False,
   "deltas_match": False,
  }
 room_t = [int(s["rung"]) for s in room_mission["structures"]
    if s["targeted"]]
 model_t = [int(s["rung"]) for s in model_mission["structures"]
    if s["targeted"]]
 room_d = {int(s["rung"]): float(s["heal_delta"])
    for s in room_mission["structures"] if s["targeted"]}
 model_d = {int(s["rung"]): float(s["heal_delta"])
    for s in model_mission["structures"] if s["targeted"]}
 deltas_match = (room_t == model_t) and all(
  abs(room_d[r] - model_d[r]) <= 1e-12 for r in model_d)
 return {
  "ok": bool(room_t == model_t and deltas_match),
  "refused": False,
  "targeted_match": bool(room_t == model_t),
  "deltas_match": bool(deltas_match),
  "room_targeted_rungs": room_t,
  "model_targeted_rungs": model_t,
  "room_heal_deltas": [room_d[r] for r in model_t] if room_t == model_t
  else [room_d[r] for r in room_t],
  "model_heal_deltas": [model_d[r] for r in model_t],
  "max_delta_deviation": (max(abs(room_d[r] - model_d[r])
         for r in model_d)
        if room_t == model_t and model_d else None),
  "law": ("Law 190 (recognition = coherence matching) / Law 195 (life = "
    "coherence maintenance) / Law 206 (the constructive "
    "progression); the equivalence is at the STRUCTURE level"),
 }


def _declaration() -> str:
 return (
  "the room person is the MODEL person's DBW with the CARRIER RUNG's "
  "digit (rung 0) set from the room's live carrier frequency via the DBW "
  "codec's inverse (f = 528·phi^(d-1); digits 1-9, no zero; a sub-water "
  "motion carrier clamps to the floor digit 1 — the original value is "
  "not invertible below the floor, Law 171); the deeper rungs' digits "
  "are the model's (the LIVE reading — the live RSSI lane reads "
  "the carrier, not the per-rung DBW); the room person's person_id is a "
  "CONTENT hash of the model's id + the room's carrier + the DBW's "
  "(rung, digit) pairs; the floor is never zero (Law 171); the mapping "
  "is a LIVE reading (SIMS §6 item 7 / B4), never a physical sensor "
  "reading of the person's per-rung state"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout
 m = build_seed_readout(live_ear=LiveEarModel())["person"]
 for f in (1.171875, 528.0, 854.0, 100000.0):
  print(f"{f:>12.6f} Hz -> digit {carrier_to_digit(f)}")
 r = room_person(m, 1.171875, carrier_rung=-13)
 print(f"room person: {r['person_id']} (model {r['model_person_id']})")
 print(f" carrier digit {r['carrier_digit']} | atomic {r['atomic_digits']}")
