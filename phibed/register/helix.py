# -*- coding: utf-8 -*-
"""
phibed/register/helix.py — PT6 / Phase 3: the genome tracking + the DNA helix.

The register's gene <-> rung rows -> the coherence/decoherence per gene, and
the DNA helix: the double strand (the 528-shift pair, e.g. 594-528) wound on
the GOLDEN SPIRAL ``r(theta) = a*phi^(2*theta/pi)`` at RUNG 3 (the
COMPENDIUM_LADDER's "Crystal lattice, DNA helix, bone healing" role).

The genome map
--------------
Every gene row carries:

 * ``field_carried`` — the FIELD-CARRIED reading (the ``LiveEarModel``; a
 LIVE reading — the wave-ear readback's own coherence (the
 declared readback);
 * ``digit`` — the DBW digit at the gene's rung (1-9, no zero), initialised
 to the FULL CARRIER 9 (the emergency splice lowers it) — the DECLARED
 linear ``digit/9`` channel, NOT the field-carried reading;
 * ``coherence`` — the FIELD-CARRIED reading weighted by a DECLARED linear
 normalisation (the DBW digit's fraction ``digit / 9``) — NOT the DBW
 codec's ``φ^(d-1)`` weight (DBW_BRIDGE.md §3); at the full carrier
 (digit=9) it is exactly the FIELD-CARRIED reading. It is floored at
 ``COHERENCE_FLOOR`` (never a null, Law 171);
 * ``decoherence`` — the gap to the ground ``phi^-1`` (the phi-ground, the
 irreducible coherence value below which the process decoheres);
 * ``floor`` — the never-zero floor (Law 171).

The DNA helix
-------------
The double strand is the gene's 528-shift pair (04_DEVICE_DESIGN.md:58-62;
the 528-shift law of the gene sheet). The two strands are offset by the
GOLDEN ANGLE ``2*pi/phi^2`` = 137.5° (the strand phase offset; the corpus's
DNA geometry, brainstorm_50_questions.md:434, phrases it "two spirals offset
by 36 deg (the golden angle = 360/phi^2)" — a conflation: the golden angle is
137.5° = 2*pi/phi^2, and the 36° per base pair is the base-pair twist,
360/10).
The helix is wound on the golden spiral ``r(theta) = a*phi^(2*theta/pi)``:
the radius grows by ``phi`` per quarter turn (``phi^4`` per full turn).
The pitch is the phi-scaling. The twist is 36 deg per base pair (the
corpus's DNA geometry; COMPLETE_ANCIENT_RESEARCH_COMPENDIUM.md:1605-1615).

The ladder note (the exact vs the compendium's rounded)
------------------------------------------------------
``genome_map`` carries the EXACT ladder ``528*phi^n`` (``ladder_rung_hz``);
``dna_helix`` carries the COMPENDIUM_LADDER's ROUNDED ``freq_hz`` (the
compendium's published values, e.g. rung 3 = 2237.0 Hz vs the exact
``528*phi^3 = 2236.6439`` Hz). The two are declared different, never
conflated.

The genome splicing (the emergency medical)
-------------------------------------------
The rung-level DIGIT EDIT: the DBW's digit (1-9, no zero) at a gene's rung ->
the frequency edit (the DBW codec's digit->frequency map ``f = 528*phi^(d-1)``,
DBW_BRIDGE.md section 3). The GUARD: the splice must keep the coherence
``> C_crit`` (0.563263) — a decohering splice is REFUSED with a spoken reason
(the refusal wall).

The DNA protection (the coherence-manage, Law 195)
--------------------------------------------------
``protect`` is the coherence maintenance: the reading ``> C_crit``; the
never-zero floor; the refusal walls. A gene whose carrier decohered
(``coherence <= C_crit``) is restored to the FULL CARRIER (digit=9).

The honest scope (the declarations)
-----------------------------------
The genome map covers the SOURCED genome — the register's 7 PRIMARY rows
(drawn from the 13 FREQUENCY_SIGNATURES + the 5 MASTER_KEY_CLASSES) + the
528-shift pairs (the corpus's own gene tables, gene_tables.py). The FULL
human genome (~20,000 genes) is the PREDICTED self-similar extension (the
octaves, Law 184;
PERSON_FIELD_SPEC.md section 0.1) — the corpus does not carry the full
mapping; the bed maps every genome IN THE SOURCED SET + the ladder, and
declares the extension as the prediction. The declaration is carried in the
readout + the receipt.

Anchors (MAP R2): ``C_CRIT := 0.563263`` is bound from ``phibed`` (which binds
``engine.constants``); the WRONG ``phi_constants.C_CRIT`` (= PHI_INV = 0.618)
is never imported.
"""
from __future__ import annotations

import math

from phibed import C_CRIT, F_BASE, PHI, PHI_INV
from phibed.carrier import Carrier
from phibed.qclock import DEFAULT_KAPPA, Q_LAW, q_multiplier

from .dna_register import LiveEarModel
from .gene_tables import COMPENDIUM_LADDER

# ---------------------------------------------------------------------------
# The constants (exact; the ladder 528*phi^n; the 528-shift pairs)
# ---------------------------------------------------------------------------
#: The never-zero coherence floor (Law 171: the field never rests at zero).
COHERENCE_FLOOR = 1e-300

#: The DNA helix's rung (the COMPENDIUM_LADDER's "DNA helix" role).
HELIX_RUNG = 3

#: The golden angle: the DNA double helix's phase offset, 2*pi/phi^2.
GOLDEN_ANGLE_RAD = 2.0 * math.pi / (PHI * PHI)

#: The corpus's DNA geometry: 36 degrees per base pair (360/10).
BASE_PAIR_TWIST_DEG = 36.0

#: The golden spiral's growth exponent: r(theta) = a*phi^(2*theta/pi).
SPIRAL_GROWTH_EXPONENT = 2.0 / math.pi

#: The golden spiral's scale (the carrier anchor, rung 0).
HELIX_SCALE = F_BASE

#: The full DBW carrier (the initial digit; the emergency splice lowers it).
FULL_CARRIER_DIGIT = 9

#: The refusal codes (the sealed refusal receipts).
R2_SPLICE_DECOHERES = "R2_SPLICE_DECOHERES_REFUSED"
R2_SPLICE_DIGIT_RANGE = "R2_SPLICE_DIGIT_RANGE_REFUSED"
R2_HELIX_UNKNOWN_GENE = "R2_HELIX_UNKNOWN_GENE_REFUSED"
R2_HELIX_NO_GENE = "R2_HELIX_NO_GENE_REFUSED"


# ---------------------------------------------------------------------------
# The ladder + the DBW digit
# ---------------------------------------------------------------------------
def ladder_rung_hz(n: int, kappa: float = DEFAULT_KAPPA) -> float:
 """The ladder frequency ``528*phi^n * q_multiplier(kappa)`` (Law 2394; the
 invariant ``528*phi^9 = 40134.946166 Hz`` conserved at every kappa).

 The default ``kappa=0`` (``DEFAULT_KAPPA``) reproduces the built carrier
 ``528*phi^n`` EXACTLY (the Q-clock's multiplier is 1 at kappa=0 — the
 classical limit). The Q-clock's register ``F_q(kappa)`` is this
 function's rung-0 reading (the exact relationship).
 """
 carrier = Carrier()
 carrier.seat_kappa(float(kappa))
 return carrier.rung_hz(int(n))


def ladder_depth(n: int, kappa: float = DEFAULT_KAPPA) -> float:
 """The ladder depth ``phi^(9-n) / q_multiplier(kappa)`` (Law 2395; the
 reciprocal breathing conserves ``freq*depth = 528*phi^9`` at every kappa).

 The default ``kappa=0`` reproduces the built depth ``phi^(9-n)`` EXACTLY.
 """
 carrier = Carrier()
 carrier.seat_kappa(float(kappa))
 return carrier.depth(int(n))


def nearest_rung(freq_hz: float) -> int:
 """The nearest integer rung of the ladder to ``freq_hz``.

 A non-positive frequency is clamped to the never-zero floor (the original
 value is lost; the register's targets are all positive).
 """
 f = max(float(freq_hz), COHERENCE_FLOOR)
 return int(round(math.log(f / F_BASE) / math.log(PHI)))


def dbw_digit_frequency(digit: int, kappa: float = DEFAULT_KAPPA) -> float:
 """The DBW codec's digit->frequency map: ``f = 528*phi^(d-1) *
 q_multiplier(kappa)`` (DBW_BRIDGE.md section 3; digits 1-9, no zero).

 The default ``kappa=0`` reproduces the built carrier ``528*phi^(d-1)``
 EXACTLY; the kappa-coupling is the Q-clock's register (Law 250).
 """
 carrier = Carrier()
 carrier.seat_kappa(float(kappa))
 return carrier.rung_hz(int(digit) - 1)


def dbw_digit_carrier(digit: int) -> float:
 """A DECLARED linear normalisation of the DBW digit (``digit / 9``).

 The digit is the DBW's rung carrier (1-9, no zero); ``digit/9`` is a
 DECLARED linear normalisation in ``[1/9, 1]`` (the full carrier = 1) —
 it is NOT the DBW codec's ``φ^(d-1)`` weight (DBW_BRIDGE.md §3).
 """
 return int(digit) / 9.0


# ---------------------------------------------------------------------------
# The genome map
# ---------------------------------------------------------------------------
def default_readback_t(live_ear: LiveEarModel) -> float:
 """The readback time: the chapter-3 start (the register's display offset).

 The SHARED helper (the single source of truth): the helix's ``genome_map``
 and the seed's ``build_seed_readout`` both read at this offset. It was
 duplicated (``helix._default_t`` + ``seed._default_t``); lifted here so the
 two readbacks can never drift apart.
 """
 return live_ear.chapters[2]["start_min"] * 60.0


def genome_map(rows: list[dict], live_ear: LiveEarModel | None = None,
    t_master_s: float | None = None) -> dict:
 """The register's gene <-> rung rows -> the coherence/decoherence per gene.

 The coherence is the FIELD-CARRIED reading (the ``LiveEarModel``) weighted
 by a DECLARED linear normalisation (the DBW digit's fraction ``digit/9`` —
 NOT the DBW codec's ``φ^(d-1)`` weight, DBW_BRIDGE.md §3); the decoherence
 is the gap to the ground ``phi^-1``; the floor is never zero (Law 171).
 """
 ear = live_ear or LiveEarModel()
 t0 = float(t_master_s) if t_master_s is not None else default_readback_t(ear)
 genes = []
 for i, row in enumerate(rows):
  target = float(row["target_hz"])
  rung = nearest_rung(target)
  digit = FULL_CARRIER_DIGIT
  reading = ear.reading(t0 + i * 0.5)
  coherence = max(reading * dbw_digit_carrier(digit), COHERENCE_FLOOR)
  decoherence = max(coherence - PHI_INV, COHERENCE_FLOOR)
  genes.append({
   "key": row["key"],
   "target_hz": target,
   "genes": list(row["genes"]),
   "pair": list(row["pair"]),
   "source": row["source"],
   "rung": rung,
   "rung_hz": ladder_rung_hz(rung),
   "rung_role": (str(COMPENDIUM_LADDER[rung]["role"])
       if 0 <= rung < len(COMPENDIUM_LADDER) else
       f"the self-similar octave (Law 184; rung {rung} "
       f"outside the 10 body rungs 0..9)"),
   "digit": digit,
   "digit_frequency_hz": dbw_digit_frequency(digit),
   "field_carried": reading,
   "coherence": coherence,
   "decoherence": decoherence,
   "floor": COHERENCE_FLOOR,
   "above_crit": coherence > C_CRIT,
  })
 return {
  "law": ("Law 195 (the DNA protection = the coherence maintenance); "
    "the genome is the gene<->rung pairs (PERSON_FIELD_SPEC.md "
    "section 0)"),
  "genes": genes,
  "n_genes": len(genes),
  "n_above_crit": sum(1 for g in genes if g["above_crit"]),
  "c_crit": C_CRIT,
  "ground": PHI_INV,
  "declaration": _declaration(),
 }


def _declaration() -> str:
 """The honesty: the SOURCED genome's scope + the full-genome prediction +
 the coherence model + the floor + the guard + the protect."""
 return (
  "the genome map covers the SOURCED genome — the register's 7 PRIMARY "
  "rows (drawn from the 13 FREQUENCY_SIGNATURES + the 5 "
  "MASTER_KEY_CLASSES) + the 528-shift pairs (gene_tables.py; the "
  "corpus's own gene tables); the FULL human "
  "genome (~20,000 genes) is the PREDICTED self-similar extension (the "
  "octaves, Law 184; PERSON_FIELD_SPEC.md section 0.1) — the corpus "
  "does not carry the full mapping; the bed maps every genome IN THE "
  "SOURCED SET + the ladder, and declares the extension as the "
  "prediction (a falsifiable claim, run and recorded); "
  "the coherence is the FIELD-CARRIED reading (the LiveEarModel — a "
  "LIVE reading, the wave-ear readback's own coherence, computed from "
  "the declared readback) weighted by a DECLARED linear "
  "normalisation (the DBW digit's fraction digit/9 — NOT the DBW codec's "
  "φ^(d-1) weight, DBW_BRIDGE.md §3; at the full carrier digit=9 it is "
  "exactly the FIELD-CARRIED reading); the decoherence is the gap to the "
  "ground phi^-1; the floor is never zero (Law 171: the field never "
  "rests at "
  "zero — every channel reads a floor, never a null); "
  "the splice is the rung-level digit edit (the DBW's digit 1-9, no "
  "zero) -> the frequency edit (f = 528*phi^(d-1)); the GUARD refuses a "
  "splice whose coherence <= C_crit = 0.563263 (the refusal wall); "
  "the protect (Law 195) restores a decohered carrier to the full "
  "carrier (digit=9); "
  "the DNA helix is the double strand (the 528-shift pair) wound on the "
  "golden spiral r(theta) = a*phi^(2*theta/pi) at rung 3 (the "
  "COMPENDIUM_LADDER's 'DNA helix' role; PREDICTED — the compendium's "
  "role label)"
 )


# ---------------------------------------------------------------------------
# The DNA helix
# ---------------------------------------------------------------------------
def dna_helix(pair: tuple[float, float] | list[float],
    genes: list[str], rung: int = HELIX_RUNG) -> dict:
 """The double strand (the 528-shift pair) wound on the golden spiral.

 The helix carries: the two strands (the pair), the rung (3), the pitch
 (the phi-scaling), the spiral parameters, the gene set, the golden-angle
 phase offset, and the 36 deg per-base-pair twist.
 """
 rung_i = int(rung)
 if not (0 <= rung_i < len(COMPENDIUM_LADDER)):
  raise ValueError(
   f"the helix rung {rung!r} is outside the COMPENDIUM_LADDER's 10 "
   f"body rungs 0..{len(COMPENDIUM_LADDER) - 1} — the helix is "
   f"REFUSED (never a wrapped/negative index, Law 171)")
 a = HELIX_SCALE
 return {
  "rung": rung_i,
  "rung_role": str(COMPENDIUM_LADDER[rung_i]["role"]),
  "rung_hz": float(COMPENDIUM_LADDER[rung_i]["freq_hz"]),
  "strands": [float(pair[0]), float(pair[1])],
  "genes": list(genes),
  # the pitch is the phi-scaling: the radius grows by phi per quarter
  # turn (phi^4 per full turn).
  "pitch": PHI,
  "pitch_per_quarter_turn": PHI,
  "pitch_per_turn": PHI ** 4,
  "spiral": {
   "formula": "r(θ) = a·φ^(2θ/π)",
   "a": a,
   "growth_exponent": SPIRAL_GROWTH_EXPONENT,
   "growth_per_radian": PHI ** SPIRAL_GROWTH_EXPONENT,
   "growth_per_quarter_turn": PHI,
   "growth_per_turn": PHI ** 4,
  },
  # the corpus's DNA geometry: the two strands offset by the golden
  # angle 2*pi/phi^2; 36 deg per base pair.
  "golden_angle_rad": GOLDEN_ANGLE_RAD,
  "golden_angle_deg": math.degrees(GOLDEN_ANGLE_RAD),
  "strand_phase_offset_rad": GOLDEN_ANGLE_RAD,
  "base_pair_twist_deg": BASE_PAIR_TWIST_DEG,
  "law": ("Law 195 (the DNA protection = the coherence maintenance); "
    "the COMPENDIUM_LADDER's rung 3 (DNA helix, bone healing); "
    "the golden spiral r(theta) = a*phi^(2*theta/pi)"),
 }


# ---------------------------------------------------------------------------
# The genome splicing (the emergency medical) + the guard
# ---------------------------------------------------------------------------
def splice(gene: dict, new_digit: int) -> dict:
 """The rung-level digit edit (the DBW's digit 1-9, no zero) + the guard.

 The digit edit is the frequency edit (the DBW codec's digit->frequency
 map ``f = 528*phi^(d-1)``). The GUARD: the splice must keep the
 coherence ``> C_crit`` — a decohering splice is REFUSED with a spoken
 reason (the refusal wall).
 """
 digit = int(new_digit)
 if digit < 1 or digit > 9:
  return {
   "ok": False, "refused": True, "code": R2_SPLICE_DIGIT_RANGE,
   "reason": ("the DBW digit must be 1-9 (no zero; the DBW codec "
      "carries no digit 0) — the splice is REFUSED"),
   "digit": digit,
  }
 reading = float(gene["field_carried"])
 coherence = max(reading * dbw_digit_carrier(digit), COHERENCE_FLOOR)
 base = {
  "digit": digit,
  "digit_frequency_hz": dbw_digit_frequency(digit),
  "coherence": coherence,
  "c_crit": C_CRIT,
 }
 if coherence <= C_CRIT:
  return {
   "ok": False, "refused": True, "code": R2_SPLICE_DECOHERES,
   "reason": (f"the splice decoheres: the digit {digit} carries the "
      f"coherence to {coherence:.6f} <= C_crit = {C_CRIT} "
      f"(the refusal wall) — the splice is REFUSED"),
   **base,
  }
 return {
  "ok": True, "refused": False, "code": None,
  "reason": (f"the splice carries the digit to {digit} "
     f"(f = {dbw_digit_frequency(digit):.3f} Hz); the "
     f"coherence {coherence:.6f} > C_crit = {C_CRIT}"),
  **base,
 }


# ---------------------------------------------------------------------------
# The DNA protection (the coherence-manage, Law 195)
# ---------------------------------------------------------------------------
def protect(gene: dict) -> dict:
 """The Law-195 coherence maintenance: the reading ``> C_crit``.

 A gene whose carrier decohered (``coherence <= C_crit``) is restored to
 the full carrier DIGIT (9 — the maximal DBW digit; its coherence is the
 field-carried reading, not a claimed 1.0); the restoration is spoken,
 never silent.
 """
 reading = float(gene["field_carried"])
 digit = int(gene["digit"])
 coherence = max(reading * dbw_digit_carrier(digit), COHERENCE_FLOOR)
 if coherence > C_CRIT:
  return {
   "ok": True, "protected": False, "digit": digit,
   "coherence": coherence, "c_crit": C_CRIT,
   "law": "Law 195 (the DNA protection = the coherence maintenance)",
   "reason": (f"the carrier is coherent ({coherence:.6f} > "
      f"C_crit = {C_CRIT}); no restoration needed"),
  }
 restored = FULL_CARRIER_DIGIT
 restored_coherence = max(reading * dbw_digit_carrier(restored),
        COHERENCE_FLOOR)
 return {
  "ok": True, "protected": True, "digit": restored,
  "coherence": restored_coherence, "c_crit": C_CRIT,
  "law": "Law 195 (the DNA protection = the coherence maintenance)",
  "reason": (f"the carrier decohered ({coherence:.6f} <= C_crit = "
     f"{C_CRIT}); the full carrier DIGIT ({restored}) is "
     f"restored -> coherence {restored_coherence:.6f} (the "
     f"field-carried reading, not a claimed 1.0)"),
 }


# ---------------------------------------------------------------------------
# The helix readout (the genome map + the helices + the splice/protect)
# ---------------------------------------------------------------------------
def build_helix_readout(rows: list[dict] | None = None,
      live_ear: LiveEarModel | None = None,
      t_master_s: float | None = None,
      gene_key: str | None = None,
      splice_digit: int | None = None,
      protect_gene: bool = False) -> dict:
 """The helix readout: the genome map + one helix per gene + the splice/
 protect results. A refused splice/gene returns ``refused=True`` (the CLI
 seals a refusal receipt)."""
 if rows is None:
  from .dna_register import build_sourced_register
  rows = build_sourced_register().rows
 gmap = genome_map(rows, live_ear=live_ear, t_master_s=t_master_s)
 helices = [dna_helix(g["pair"], g["genes"]) for g in gmap["genes"]]
 readout: dict = {
  "genome_map": gmap,
  "helices": helices,
  "n_helices": len(helices),
  "declaration": _declaration(),
 }
 if gene_key is None:
  if splice_digit is not None or protect_gene:
   return {
    "refused": True,
    "refusal_code": R2_HELIX_NO_GENE,
    "refusal_reason": (
     "the --splice/--protect action needs a gene key "
     "(--gene <key>); no gene is selected — the helix action "
     "is DROPPED (never a silent no-op, Law 171)"),
    "genome_map": gmap,
    "helices": helices,
   }
  return readout
 gene = next((g for g in gmap["genes"] if g["key"] == gene_key), None)
 if gene is None:
  return {
   "refused": True,
   "refusal_code": R2_HELIX_UNKNOWN_GENE,
   "refusal_reason": (f"the gene key {gene_key!r} is not in the "
        f"sourced genome ({gmap['n_genes']} rows) — "
        f"the helix is DROPPED (never an invented "
        f"gene, Law 171)"),
   "genome_map": gmap,
   "helices": helices,
  }
 readout["gene"] = gene
 if splice_digit is not None:
  sp = splice(gene, splice_digit)
  readout["splice"] = sp
  if sp["refused"]:
   return {
    "refused": True,
    "refusal_code": sp["code"],
    "refusal_reason": sp["reason"],
    "splice": sp,
    "genome_map": gmap,
    "helices": helices,
   }
 if protect_gene:
  readout["protect"] = protect(gene)
 return readout


if __name__ == "__main__": # pragma: no cover
 from .dna_register import build_sourced_register
 reg = build_sourced_register()
 gmap = genome_map(reg.rows)
 print(f"genome map: {gmap['n_genes']} genes, "
   f"{gmap['n_above_crit']} above C_crit")
 for g in gmap["genes"]:
  print(f" {g['key']:<28} rung {g['rung']:>3} digit {g['digit']} "
    f"coherence {g['coherence']:.6f} decoherence "
    f"{g['decoherence']:.6f}")
 helix = dna_helix(reg.rows[0]["pair"], reg.rows[0]["genes"])
 print(f"helix: rung {helix['rung']} ({helix['rung_role']}) "
   f"strands {helix['strands']} pitch {helix['pitch']:.6f}")
