# -*- coding: utf-8 -*-
"""
phibed/drive/rung_law.py — THE named κ=1 step (PT5; BUILD_PLAN Task 5).

05_WAVE_CLI_DEVICE.md:142-144 / PLAN.md PT5 / RESEARCH.md §1 PT5:

 rung = nearest_ladder(7.83·φⁿ or 528·φᵏ, tolerance = Fano-BW(gen))
 pair = (528, 528 + Δ) for gene targets (the 528-shift law)
   = (c, c + rung) for Schumann-band envelopes

The Fano BW tolerance is EXPOSED as a parameter (default 5 % of the gene
target — the corpus's composition-verification tolerance, 01_PHI_COMPOSITION
_RULES.md:271; RESEARCH O1). No numeric Fano Γ is pinned anywhere in the
corpus, so the tolerance is a declared parameter, recorded in the manifest.

L2 DECLARATION (the beat): ``beat_hz(pair)`` returns the κ→0 ENVELOPE of
Law 249. The law's full form is
``f_beat_phi(κ) = |f1 − f2|·(1 + κ(φ−1)) + κ·φ⁻¹·f_ground``; at the declared
κ=1 step the frequency correction is NOT applied — the κ=1 coupling is
carried by the amplitude/phase of the pair, not by the frequency. The build
therefore records the κ→0 envelope explicitly (the L2 fix).

L5 REATTRIBUTION: the 528·φᵏ comb ladder is Law 2394/2395 (the geometric
ladder). Law 999 is the arithmetic comb (``f_n = f_ceo + n·f_rep`` at κ=0);
it is NOT the geometric ladder the build realizes.

Gene pairs (04:58-62; RESEARCH §2): 66 -> 594/528, 174 -> 702/528,
360 -> 888/528, 415 -> 943/528, 528 -> 1056/528. The 04 doc prints the pair
as (528+Δ, 528); the campaign's docs write (528, 528+Δ) — the same two
carriers, the beat |f1 − f2| = Δ either way.
"""
from __future__ import annotations

from phibed import BEAT_S, PHI, F_BASE
from phibed.carrier import Carrier

SCHUMANN_BASE_HZ = 7.83
COMB_BASE_HZ = F_BASE   # 528.0

#: The 528-shift gene pairs (04:58-62; the campaign's (528, 528+Δ) order).
GENE_PAIRS = {
 66: (528.0, 594.0),
 174: (528.0, 702.0),
 360: (528.0, 888.0),
 415: (528.0, 943.0),
 528: (528.0, 1056.0),
}

#: The default Fano BW tolerance fraction (RESEARCH O1).
FANO_BW_DEFAULT_FRACTION = 0.05


def schumann_ladder(n: int = 11) -> list[float]:
 """The 7.83·φⁿ macro loops (54 deck n=0..10)."""
 return [SCHUMANN_BASE_HZ * PHI ** k for k in range(n)]


def comb_ladder(n: int = 10) -> list[float]:
 """The 528·φᵏ comb rungs (Law 2394/2395), read back through the
 resident carrier (Stage 2 item 9b): kappa seated at the classical
 register 0.0, each rung computed in the form and read back."""
 carrier = Carrier()
 carrier.seat_kappa(0.0)
 return [carrier.rung_hz(k) for k in range(n)]


def fano_bw_tolerance(gene_target_hz: float,
      fraction: float = FANO_BW_DEFAULT_FRACTION) -> float:
 """The Fano BW tolerance: a fraction of the gene target (default 5 %)."""
 return float(fraction) * float(gene_target_hz)


def nearest_ladder(target_hz: float, ladder: list[float],
     tolerance_hz: float) -> float | None:
 """The nearest ladder rung to ``target_hz`` within ``tolerance_hz``.

 Returns ``None`` when no rung is inside the tolerance — the step never
 invents a rung (the absent-is-spoken discipline).
 """
 if not ladder:
  return None
 best = min(ladder, key=lambda f: abs(f - target_hz))
 return float(best) if abs(best - target_hz) <= tolerance_hz else None


def select_rung(target_hz: float, band: str = "comb",
    gene_target_hz: float | None = None,
    tolerance_hz: float | None = None,
    fano_fraction: float = FANO_BW_DEFAULT_FRACTION) -> dict:
 """THE named κ=1 step.

 ``rung = nearest_ladder(7.83·φⁿ or 528·φᵏ, tolerance = Fano-BW(gen))``.
 ``band`` selects the ladder (``"schumann"`` or ``"comb"``). The tolerance
 defaults to ``fano_bw_tolerance(gene_target_hz or target_hz)``.
 """
 ladder = schumann_ladder() if band == "schumann" else comb_ladder()
 if tolerance_hz is None:
  ref = gene_target_hz if gene_target_hz is not None else target_hz
  tolerance_hz = fano_bw_tolerance(ref, fano_fraction)
 rung = nearest_ladder(target_hz, ladder, tolerance_hz)
 return {
  "rung_hz": rung,
  "target_hz": float(target_hz),
  "band": band,
  "ladder_hz": ladder,
  "tolerance_hz": float(tolerance_hz),
  "fano_fraction": float(fano_fraction),
  "dev_hz": (abs(rung - target_hz) if rung is not None else None),
  "beat_s": BEAT_S,
  "step": "nearest_ladder(7.83*phi^n or 528*phi^k, tolerance=Fano-BW(gen))",
 }


def gene_pair(gene_target_hz: float) -> tuple[float, float]:
 """``pair = (528, 528 + Δ)`` for a gene target (the 528-shift law)."""
 delta = float(gene_target_hz)
 return (COMB_BASE_HZ, COMB_BASE_HZ + delta)


def schumann_pair(carrier_hz: float, rung_hz: float) -> tuple[float, float]:
 """``pair = (c, c + rung)`` for a Schumann-band envelope."""
 return (float(carrier_hz), float(carrier_hz) + float(rung_hz))


def beat_hz(pair: tuple[float, float]) -> float:
 """The beat |f1 − f2| of a pair — the κ→0 ENVELOPE of Law 249.

 L2 DECLARATION: the emitted beat is the κ→0 limit of Law 249. At the
 declared κ=1 step the frequency correction is NOT applied; the κ=1
 coupling is carried by the amplitude/phase, not the frequency.

 The FIELD beat ``BEAT_S`` (φ⁻¹ s) is the substrate's declared time
 constant, carried on the beat surfaces (``select_rung`` / ``synth_beat``)
 — a DECLARED constant, never a measured period of the acoustic beat.
 """
 return abs(pair[1] - pair[0])


def beat_period_s() -> float:
 """The field beat ``BEAT_S = φ⁻¹ = 0.6180339887 s`` (the substrate's
 constant; the Law-249 beat's declared field period)."""
 return BEAT_S
