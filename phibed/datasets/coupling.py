# -*- coding: utf-8 -*-
"""
phibed/datasets/coupling.py — the DEEPER COUPLING (Task O.2).

The dataset's REAL physiological features -> the field's RUNG COHERENCE, via
the phi physics's saturating model (Law 195: life = coherence maintenance;
Law 206: the saturating transport). The mapping is the task's declared form:

 C = C_crit + (1 - C_crit) * g(feature)

where ``g`` is a DECLARED monotone map of the normalized feature, floored at
``phi^-1`` (the never-zero ground, Law 171) and never zero. Each lane declares
its feature + its half-saturation constant + its DIRECTION (a declared
physiological convention, never a fitted parameter):

 lane  feature    half-scale direction rung
 ecg  rmssd_ms    100.0 ms +1   5 (heart rhythm)
 bone  edge_density   0.05  -1   3 (bone healing)
 genome gc_fraction   0.5   +1   3 (DNA helix)
 virus gc_fraction   0.5   +1   6 (immune response)
 clinvar pathogenicity_score 0.5   -1   6 (immune response)

The map (the saturating model, Law 206's monotone transport):

 direction +1: u = feature / (feature + K)  (saturates at 1)
 direction -1: u = K / (K + feature)    (saturates at 1 as the
              feature -> 0)
 g = phi^-1 + (1 - phi^-1) * u
 C = C_crit + (1 - C_crit) * g

The floor: ``g >= phi^-1`` for every feature, so ``C >= C_crit + (1-C_crit)*
phi^-1 = 0.8331813101446628`` — the field never rests at zero (Law 171).

THE HONEST LINE: the coupling is a DECLARED phi-physics map (the feature -> the
rung's coherence), NOT a conventional ML fit — no training, no parameters, no
held-out set. A feature that cannot be computed reads the floor (the declared
minimum), never a synthesized value. The verdict is [DECLARED]; the heal is
the coherence delta.
"""
from __future__ import annotations

from dataclasses import dataclass

from phibed import C_CRIT, PHI_INV
from phibed.register.gene_tables import COMPENDIUM_LADDER

#: The never-zero coherence floor of the coupled reading (the phi-ground):
#: C_min = C_crit + (1 - C_crit) * phi^-1.
COUPLED_FLOOR = C_CRIT + (1.0 - C_CRIT) * PHI_INV


@dataclass(frozen=True)
class CouplingSpec:
 """One lane's declared feature -> rung-coherence coupling."""

 lane: str
 rung: int
 feature: str
 half_scale: float
 direction: int
 law: str
 note: str

 @property
 def rung_role(self) -> str:
  return str(COMPENDIUM_LADDER[int(self.rung)]["role"])


#: The DECLARED coupling specs (the constants are exact; the half-scales are
#: declared physiological scales, NOT fitted).
COUPLING: dict[str, CouplingSpec] = {
 "ecg": CouplingSpec(
  lane="ecg", rung=5, feature="rmssd_ms", half_scale=100.0,
  direction=+1, law="Law 195 (coherence maintenance) / Law 206 (saturating)",
  note=("the heart's rhythm coherence rises with the vagal modulation "
    "(the RMSSD, the short-term HRV); the half-scale 100 ms is the "
    "declared short-term HRV scale")),
 "bone": CouplingSpec(
  lane="bone", rung=3, feature="edge_density", half_scale=0.05,
  direction=-1, law="Law 195 (coherence maintenance) / Law 206 (saturating)",
  note=("the bone's structural coherence FALLS with the edge density "
    "(the fracture-line / texture proxy); the half-scale 0.05 is the "
    "declared edge-density scale")),
 "genome": CouplingSpec(
  lane="genome", rung=3, feature="gc_fraction", half_scale=0.5,
  direction=+1, law="Law 195 (coherence maintenance) / Law 206 (saturating)",
  note=("the genome's carrier coherence rises with the GC fraction (the "
    "GC pair's triple-hydrogen-bond stability); the half-scale 0.5 "
    "is the declared genomic GC scale")),
 "virus": CouplingSpec(
  lane="virus", rung=6, feature="gc_fraction", half_scale=0.5,
  direction=+1, law="Law 195 (coherence maintenance) / Law 206 (saturating)",
  note=("the viral genome's carrier coherence rises with the GC fraction "
    "(the GC pair's triple-hydrogen-bond stability); the half-scale "
    "0.5 is the declared genomic GC scale")),
 "clinvar": CouplingSpec(
  lane="clinvar", rung=6, feature="pathogenicity_score", half_scale=0.5,
  direction=-1, law="Law 195 (coherence maintenance) / Law 206 (saturating)",
  note=("the variant's coherence FALLS with the ClinVar CLNSIG "
    "pathogenicity (the declared ordinal score); the half-scale 0.5 "
    "is the uncertain midpoint")),
}


# ---------------------------------------------------------------------------
# The saturating map
# ---------------------------------------------------------------------------

def normalized_feature(value: float, half_scale: float, direction: int) -> float:
 """The DECLARED monotone normalization ``u`` of a feature into [0, 1].

 direction +1: ``u = feature / (feature + K)`` (saturates at 1).
 direction -1: ``u = K / (K + feature)``  (saturates at 1 as the
             feature -> 0).
 """
 x = max(float(value), 0.0)
 k = max(float(half_scale), 1e-300)
 if direction > 0:
  return x / (x + k)
 return k / (k + x)


def g_map(value: float, half_scale: float, direction: int) -> float:
 """The normalized feature ``g`` in [phi^-1, 1] (the floor is never zero)."""
 u = normalized_feature(value, half_scale, direction)
 return PHI_INV + (1.0 - PHI_INV) * u


def couple(value: float, half_scale: float, direction: int) -> float:
 """The coupled rung coherence ``C = C_crit + (1 - C_crit) * g``."""
 return C_CRIT + (1.0 - C_CRIT) * g_map(value, half_scale, direction)


def coupled_coherence(lane: str, features: dict) -> float:
 """The coupled rung coherence for a sample's feature dict.

 A feature that is absent/unreadable reads the floor (the declared minimum
 coherence), never a synthesized value (Law 171).
 """
 spec = COUPLING[lane]
 value = features.get(spec.feature)
 if value is None:
  return COUPLED_FLOOR
 try:
  v = float(value)
 except (TypeError, ValueError):
  return COUPLED_FLOOR
 if v != v or v in (float("inf"), float("-inf")): # NaN / inf guard
  return COUPLED_FLOOR
 return couple(v, spec.half_scale, spec.direction)


def declaration() -> str:
 """The honesty: the coupling is DECLARED, not fitted; the floor; the
 verdict; the no-cure line."""
 return (
  "the coupling is a DECLARED phi-physics map (the feature -> the rung's "
  "coherence) via the saturating model C = C_crit + (1 - C_crit)*g(feature), "
  "where g = phi^-1 + (1 - phi^-1)*u is a DECLARED monotone normalization "
  "(u = feature/(feature+K) for the coherence-rising lanes, u = K/(K+feature) "
  "for the coherence-falling lanes), floored at phi^-1 and never zero; "
  "the half-scales are DECLARED physiological scales, NOT fitted "
  "parameters — no training, no parameters, no held-out set; "
  f"the coupled floor is C_crit + (1 - C_crit)*phi^-1 = {COUPLED_FLOOR:.6f} "
  "(the field never rests at zero, Law 171); a feature that cannot be "
  "computed reads the floor, never a synthesized value; "
  "the verdict is [DECLARED] — the heal is the coherence delta toward "
  "the healthy baseline, "
 )


if __name__ == "__main__": # pragma: no cover
 print(f"coupled floor: {COUPLED_FLOOR:.6f}")
 for lane, spec in COUPLING.items():
  print(f" {lane:<8} rung {spec.rung} ({spec.rung_role}) "
    f"{spec.feature} K={spec.half_scale} dir={spec.direction:+d}")
