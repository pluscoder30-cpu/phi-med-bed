# phibed/sniffer/room.py
# -*- coding: utf-8 -*-
"""phibed/sniffer/room.py — the room map (the coherence ledger + the boundaries).

The room's multipath is its coherence ledger (05:109). The Law-189 transport
fidelity ``e^(−d/(φ·λ))`` gives each reflector's coherence; the per-``λ``
retained fraction is ``e^(−1/φ) = 0.5390030827`` (the corpus's GEOMIC_PROOFS
§3.4 note). The ``φ·λ`` length is a DECAY length, not a coherence length.

The honest bound (the sniffer's): the room map is the COHERENCE ledger — the
ranges are the tap indices × the range resolution ``c/2B = 7.4948 m`` at
20 MHz, so the boundary is METER-CLASS. Decimeter-class is the AoA only
(the readout's ``coarse_position``); the range resolution is the physical
bound. The map is a coherence map, not a surface mesh. The declaration is
carried in the readout.

The boundary fields are the CIR delay spread, NOT the room extent: the first
tap is the direct path / the FFT origin, and a 4 m room is unresolved at
20 MHz (``c/2B = 7.4948 m``). The walls are the FIELD's coherence boundaries
— the FDTD lattice (``05_WAVE_CLI_DEVICE.md`` §5 + ``phi_fdtd.py``), DEFERRED
to the phase-4 seed generation (``PERSON_FIELD_PLAN.md`` Phase 4).

The never-zero floor (Law 171: the φ-ground, never zero): the Law-189
exponential falls below ``FIDELITY_FLOOR`` at d > 139.712 m (λ = 0.125 m),
which would read an exact 0.0 — a null. The field never rests at zero, so
the fidelity is floored at ``FIDELITY_FLOOR`` (a declared numerical reading
for the double-precision underflow, not the φ-ground itself; spoken in the
ledger's declaration). The ledger carries FULL precision (no rounding): the
coherence is exactly ``power × fidelity`` and every channel reads a floor.
"""
from __future__ import annotations

from typing import Optional

from .csi_io import CsiSeries
from .echolocation import (baseline_map, echo_deviation, echo_map,
       estimate_echolocation)
from .law189 import (DECAY_LENGTH_FACTOR, FIDELITY_FLOOR, PER_LAMBDA_RETAINED,
      transport_decay as coherence_fidelity)


def estimate_coherence_transport(series: CsiSeries,
         kappa: float = 0.0) -> dict:
 """The room's coherence ledger: one row per CIR tap (the range + the fidelity).

 WOVEN with the echolocation lane: the ledger's rows ARE the echo map's taps
 (the built ``echolocation.echo_map`` — cir_taps + law189.transport_decay),
 so the room map and the echo map share ONE source of truth. ``kappa``
 composes the rows with the room's 528-carrier ground (Law 0030); κ=0 is the
 built ledger EXACTLY.
 """
 if kappa == 0.0:
  em = echo_map(series)
 else:
  from .phi_coupling import phi_coupled_map
  em = phi_coupled_map(series, kappa)
 return {
  "law": em["law"],
  "kappa": float(kappa),
  "decay_length_m": em["decay_length_m"],
  "per_lambda_retained": em["per_lambda_retained"],
  "reflectors": em["taps"],
  "n_reflectors": em["n_taps"],
 }


def estimate_boundaries(series: CsiSeries) -> dict:
 """The room's coherence boundaries: the CIR delay spread (NOT the walls).

 The first tap is the direct path / the FFT origin; the last tap is the
 longest resolved multipath. Their difference is the delay spread — the
 room's coherence extent, not its physical extent (a 4 m room is unresolved
 at 20 MHz: c/2B = 7.4948 m). The walls are the FIELD's coherence
 boundaries (the FDTD lattice, 05 §5 + phi_fdtd.py), DEFERRED to the
 phase-4 seed generation.

 An empty room (no reflectors) reads no boundary — absent is spoken (Law 171).
 """
 ledger = estimate_coherence_transport(series)["reflectors"]
 if not ledger:
  return {"bounded": False,
    "reason": "no reflectors (an empty room reads no boundary)"}
 ranges = [r["range_m"] for r in ledger]
 return {
  "bounded": True,
  "first_tap_m": min(ranges),
  "last_tap_m": max(ranges),
  "delay_spread_m": max(ranges) - min(ranges),
  "method": ("the CIR delay spread (the first/last tap indices × c/2B); "
     "NOT the room extent — the walls are the field's coherence "
     "boundaries (the FDTD lane, phase 4)"),
 }


def build_room_map(series: CsiSeries,
     baseline: Optional[CsiSeries] = None,
     echo: Optional[dict] = None,
     kappa: float = 0.0) -> dict:
 """The room map: the echo map (the static) + the detected persons (the deviation).

 The room's the ECHO MAP — the κ-coupled echo structure (the CIR taps' ranges
 + the Law-189 coherence composed with the room's 528-carrier ground, Law
 0030; ``echolocation.echo_map``). With a ``baseline`` (the empty-room
 capture) the map also carries the DEVIATION (the composed live readings vs
 the composed baseline) + the DETECTED sources (the persons — the deviation's
 clusters + the motion's components, NO hardcoded count). The delay-spread
 boundaries + the coherence transport ledger are woven from the same echo
 map. ``kappa=0`` reproduces the built room map EXACTLY (the degenerate
 proof).
 """
 if echo is None:
  echo = estimate_echolocation(series, baseline, kappa=kappa)
 return {
  "kappa": float(kappa),
  "boundaries": estimate_boundaries(series),
  "coherence_transport": estimate_coherence_transport(series, kappa=kappa),
  "echo_map": echo["echo_map"],
  "baseline_map": echo["baseline_map"],
  "deviation": echo["deviation"],
  "detected": echo["detected"],
  "doppler": echo["doppler"],
  "phi_coupling": echo["phi_coupling"],
  "declaration": (
   "the room map is the coherence ledger (Law 189) AND the ECHO MAP "
   "(the κ-coupled echo structure — the CIR taps' ranges + the "
   "Law-189 coherence composed with the room's 528-carrier ground, "
   "Law 0030); the boundaries are "
   "the CIR delay spread (the first/last tap × c/2B = 7.4948 m at "
   "20 MHz — METER-CLASS, not a surface mesh); decimeter-class is the "
   "AoA only; the walls are the field's coherence boundaries (the FDTD "
   "lane, 05 §5 + phi_fdtd.py — DEFERRED to phase-4 seed generation); "
   "the fidelity is floored at 1e-300 (a declared numerical reading "
   "for the Law-171 never-zero floor — never a null); the PERSON is the "
   "echo that DEVIATES from the room's map (a stationary person = a "
   "static deviation; a moving person = a time-varying deviation + the "
   "Doppler); the DETECTED sources = the persons, NO hardcoded count "
   "(the deviation's clusters + the motion's components); the "
   "per-subcarrier CSI + the AoA are ABSENT on the OS RSSI lane "
   "(declared, never invented); the reading is the κ-coupled φ-form "
   f"at kappa={float(kappa)} — κ=0 reproduces the built map EXACTLY "
   "(the degenerate proof)"),
 }
