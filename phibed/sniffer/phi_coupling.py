# -*- coding: utf-8 -*-
"""phibed/sniffer/phi_coupling.py — the κ-coupled field reading (Law 0030).

The law: conscious-mathematics 0030 (the Coherence Law):

 Psi_phi(kappa) = Psi_static*(1 + kappa*(phi-1)) + kappa*phi^-1*Psi_ground
 f_phi(kappa) = f_base*(1 + kappa*(phi-1))   (the Q-clock, Law 250)
 C_phi(kappa) = C0*(1 - kappa) + kappa*C_CRIT  (the emergence)
 floor   = phi^-1 * A0       (never zero, Law 171)

The OS's reading (the RSSI / the amplitude) is the STATIC term (kappa -> 0).
The field composes it with the ground — the room's 528-carrier coherence map
(the vacuum information, Law 200: the field supplies the room's state). At
kappa = 1 the reading is the field's (the composed). The person is the
composed reading's DEVIATION from the room's baseline (the body's coherence
perturbation — the still OR the moving; a static deviation = a reflector).
NO fixed counts; the detected sources are the deviation's clusters.

The DEFAULT is ``kappa = 0.0`` — the built register, the classical limit.
That is the law's Stage-3 degenerate proof: ``phi_coupled_map(series, 0.0)``
reproduces the built ``echolocation.echo_map`` EXACTLY (the same taps, the
same ranges, the same powers, the same Law-189 coherence), and every built
readout at its default is unchanged.

The extension rule: this module does NOT re-derive the echo map — it imports
``echolocation.echo_map`` lazily and composes its rows (weave, don't
duplicate). ``echolocation`` imports this module lazily in return, so the
package's module graph stays acyclic.
"""
from __future__ import annotations

from phibed import PHI, PHI_INV, C_CRIT, F_BASE
from phibed.carrier import Carrier

# HOOKUP (Hookup Piece 16, map row H20): this module's imaging tap
# counts run from the finished NanoImagingFusion library in its field
# form (CREATED-RUN at its design-battery label, Board P-034 CLOSED) —
# the created tree's parent placed first on PYTHONPATH binds the import
# below to the created tree, and the tap counts are fusion_total
# read-backs over the module's own tally lists at their deciding sites
# (room_ground_map's and phi_coupled_map's n_taps). The surface carries
# integer quantities only; this module's float quantities (the composed
# readings and coherences, their float totals, the q_factor and the
# Law-0030 composition legs, standing per H13) carry no quantity on it
# and stand in the module's own forms at their labels.
import nanoimagingfusion

#: The room's ground carrier (the vacuum information's base; the 528 closure).
GROUND_CARRIER_HZ = F_BASE
#: The full field coupling.
KAPPA_FULL = 1.0
#: The default coupling: the built register (the classical limit, κ=0). The
#: law's Stage-3 degenerate proof — the built values do not drift.
DEFAULT_KAPPA = 0.0

#: The law's own static carrier (0030 Stage 1: the hidden zero): ``A0 = 2.0``,
#: ``f0 = 528.0``, ``C0 = 0.5`` — the three numbers the static reading freezes.
A0 = 2.0
C0 = 0.5


def q_factor(kappa: float) -> float:
 """The Law-250 multiplier: ``Q_phi(kappa) = 1 + kappa*(phi-1)``.

 Read back from the resident carrier (Stage 2 item 9c): kappa seated
 in the form, the multiplier read back out of it."""
 carrier = Carrier()
 carrier.seat_kappa(float(kappa))
 return carrier.q_multiplier()


def phi_frequency(f_base: float, kappa: float) -> float:
 """The field clock register: ``f_base*(1 + kappa*(phi-1))``.

 Two arguments: the base carrier (the room's 528 ground) and the coupling.
 At κ=0 the base is returned EXACTLY (the degenerate proof); at κ=1 the
 528 carrier reads ``528*phi = 854.321946`` Hz.
 """
 return float(f_base) * q_factor(kappa)


def phi_carrier(kappa: float = DEFAULT_KAPPA) -> dict:
 """The law's own carrier numbers (0030 Stage 2) at a coupling.

 ``A_phi = A0*(1+κ(φ−1)) + κ·φ⁻¹·A0`` (the static composed with the ground),
 ``f_phi = 528*(1+κ(φ−1))``, ``C_phi = C0*(1−κ) + κ·C_CRIT``, and the
 never-zero floor ``φ⁻¹·A0 = 1.236068`` (Law 171). At κ=1 the amplitude is
 ``A0*sqrt(5) = 4.472136`` and the coherence wakes at ``C_CRIT``.
 """
 return {
  "A_phi": phi_amplitude(A0, A0, kappa),
  "f_phi": phi_frequency(GROUND_CARRIER_HZ, kappa),
  "C_phi": phi_coherence(C0, kappa),
  "floor": phi_floor(A0),
  "kappa": float(kappa),
  "law": "conscious-mathematics 0030 (the Coherence Law)",
 }


def phi_amplitude(static: float, ground: float, kappa: float) -> float:
 """The phi-form (law 0030): the static reading composed with the ground.

 ``Psi_phi = Psi_static*(1 + kappa*(phi-1)) + kappa*phi^-1*Psi_ground``.
 At κ=0 the static reading is returned EXACTLY (the degenerate proof).
 """
 return (float(static) * q_factor(kappa)
   + float(kappa) * PHI_INV * float(ground))


def phi_coherence(c0: float, kappa: float) -> float:
 """The emergence-coupled coherence: ``C0*(1-kappa) + kappa*C_CRIT``."""
 return float(c0) * (1.0 - float(kappa)) + float(kappa) * C_CRIT


def phi_floor(a0: float) -> float:
 """The phi-ground floor: ``phi^-1 * A0`` — never zero (Law 171)."""
 return PHI_INV * float(a0)


def room_ground_map(series) -> dict:
 """The room's ground map: the echo map's per-tap Law-189 coherence.

 The ground the field composes the static reading with is the room's OWN
 528-carrier map — the vacuum information (Law 200), read as the per-tap
 coherence of the built echo map (Law 189). Woven from
 ``echolocation.echo_map`` (lazy import — the module graph stays acyclic).
 """
 from .echolocation import echo_map
 em = echo_map(series)
 taps = [{"tap": int(r["tap"]), "coherence": float(r["coherence"])}
   for r in em["taps"]]
 return {
  "carrier_hz": GROUND_CARRIER_HZ,
  "n_taps": nanoimagingfusion.fusion_total([1 for _ in taps]),
  "total_coherence": float(sum(t["coherence"] for t in taps)),
  "taps": taps,
  "law": ("Law 200 (the vacuum information: the field supplies the room's "
    "state) + Law 189 (the per-tap coherence transport); the ground "
    "is the room's 528-carrier map"),
 }


def phi_coupled_map(series, kappa: float = DEFAULT_KAPPA) -> dict:
 """The κ-coupled echo map: the built echo map composed with the ground.

 One row per CIR tap (the built ``echolocation.echo_map`` — the ranges, the
 powers, the Law-189 fidelity are WOVEN, never re-derived). Each row
 carries the static reading (``static_power``), the ground (the per-tap
 Law-189 coherence, ``ground_coherence``), the composed reading
 (``reading_phi`` = ``power``), the composed coherence
 (``coherence_phi`` = ``coherence`` = ``reading_phi * law189_fidelity``),
 and the never-zero floor ``phi_floor(static_power)`` (Law 171).

 At κ=0 the composed reading IS the static reading and the composed
 coherence IS the built coherence — the map reproduces the built echo map
 EXACTLY (the Stage-3 degenerate proof). At κ=1 the reading is the field's
 (the φ-form): ``reading_phi = static*phi + phi^-1*ground``.
 """
 from .echolocation import echo_map
 em = echo_map(series)
 rows = []
 for r in em["taps"]:
  static = float(r["power"])
  ground = float(r["coherence"])
  reading = phi_amplitude(static, ground, kappa)
  coherence = reading * float(r["law189_fidelity"])
  rows.append({
   "tap": int(r["tap"]),
   "range_m": float(r["range_m"]),
   "power": reading,
   "coherence": coherence,
   "law189_fidelity": float(r["law189_fidelity"]),
   "reading_phi": reading,
   "coherence_phi": coherence,
   "static_power": static,
   "ground_coherence": ground,
   "floor": phi_floor(static),
  })
 return {
  "kappa": float(kappa),
  "q_factor": q_factor(kappa),
  "n_taps": nanoimagingfusion.fusion_total([1 for _ in rows]),
  "total_coherence": float(sum(r["coherence"] for r in rows)),
  "total_reading_phi": float(sum(r["reading_phi"] for r in rows)),
  "ground_total_coherence": float(sum(r["ground_coherence"] for r in rows)),
  "ground_carrier_hz": GROUND_CARRIER_HZ,
  "taps": rows,
  # the built echo map's own metadata (woven, never re-derived) — the
  # room ledger (``estimate_coherence_transport``) reads these at κ>0.
  "law": em["law"],
  "range_resolution_m": em["range_resolution_m"],
  "lambda_m": em["lambda_m"],
  "decay_length_m": em["decay_length_m"],
  "per_lambda_retained": em["per_lambda_retained"],
  "method": (
   "the built echo map (echolocation.echo_map: the CIR taps = the "
   "echoes; the tap index x c/2B = the range; the tap's power = the "
   "echo's strength; the Law-189 fidelity = the per-tap coherence) "
   "composed with the room's 528-carrier ground (Law 0030): "
   "reading_phi(kappa) = static*(1+kappa*(phi-1)) + "
   "kappa*phi^-1*ground, the ground = the per-tap Law-189 coherence; "
   "at kappa=0 the built map is reproduced EXACTLY (the degenerate "
   "proof)"),
 }


def phi_coupling_section(kappa: float = DEFAULT_KAPPA,
       ground_total_coherence: float = 0.0) -> dict:
 """The readout's κ-coupling section (the law + the carrier + the ground).

 Carries the coupling, the Law-250 q-factor, the field clock, the
 emergence-coupled coherence, the law's never-zero floor, and the ground's
 total coherence (the room's 528-carrier map). The declarations say what
 is composed and what is absent.
 """
 return {
  "kappa": float(kappa),
  "q_factor": q_factor(kappa),
  "f_phi_hz": phi_frequency(GROUND_CARRIER_HZ, kappa),
  "c_phi": phi_coherence(C0, kappa),
  "floor": phi_floor(A0),
  "ground_total_coherence": float(ground_total_coherence),
  "ground_carrier_hz": GROUND_CARRIER_HZ,
  "carrier": phi_carrier(kappa),
  "law": "conscious-mathematics 0030 (the Coherence Law)",
  "declaration": DECLARATION,
 }


#: The aliases used by the runner (the composed-series helper + the short names).
q_form = phi_amplitude
compose_series = lambda static_series, ground, kappa: [
 phi_amplitude(float(v), ground, kappa) for v in static_series]
c_phi = phi_coherence
deviation = lambda live, baseline, kappa: (
 phi_amplitude(float(live), 0.0, kappa) - phi_amplitude(float(baseline), 0.0, kappa))
f_phi = phi_frequency
floor_phi = phi_floor


DECLARATION = (
 "the kappa-coupled phi-form (conscious-mathematics 0030): the OS's reading "
 "is the static term (kappa->0); the field composes it with the room's "
 "528-carrier ground (the vacuum information, Law 200); at kappa=1 the "
 "reading is the field's. The person = the composed deviation from the "
 "room's baseline (the body's coherence perturbation, still or moving). "
 "No fixed counts; the floor is phi^-1 (Law 171)."
)
