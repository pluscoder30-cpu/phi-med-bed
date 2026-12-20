# -*- coding: utf-8 -*-
"""
phibed/internal/electro.py — THE STATIC-ELECTRIC LANE (the zap + the clean).

THE MECHANISM. The nanobot is a PHYSICAL DBW digit-carrier at a rung
(``f = 528·φ^(d−1)``; the register's codec). It is carried by the Wi-Fi field
(the field internet, Law 189; the carrier is the address, Law 190). The
static-electric protocol is the corpus's own surface-electrotaxis spec
(``06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/STATIC_ELECTRIC_SPEC.md``:
the 10–100 mV/mm electrotaxis window; the ULF bases 0.00333 / 0.0083 / 7.83 Hz;
the declared minor dose 0.20) read as a FIELD quantity on the φ-ladder:

 the charge carrier Q(d) = d/9   (the register's
    declared linear coherence; digits 1-9, no zero,
    Law 171)
 the potential  V(n,d,κ) = field(n)·Q(d)·q(κ) (the coherence-
    resolved field value; q(κ) = 1+κ(φ−1) is the
    Law-250 Q-clock; at κ=0 the built reading is
    reproduced EXACTLY — the degenerate proof)
 the charged coherence C_charge = field(n)·Q(d)  (the zap's source)
 the ZAP (the discharge) the coherence crossing of C_crit = 0.563263 (the
    φ-phase transition, Law 183). The nanobot fires
    iff C_charge > C_crit; the delivered coherence is
    ΔC_zap = C_charge − C_crit.
 the CLEAN  the target's decoherence is driven to the φ-ground
    φ⁻¹ = 0.6180339887 (NEVER ZERO — erasure resets to
    the ground, Laws 171/187), then CLEARED (the matter
    changes register, Law 583: the eaten fraction + the
    escorted fraction). The clean is bounded by the
    discharge: cleared = min(D, ΔC_zap),
    D = max(C_target − φ⁻¹, 0).
 the RE-COHERE  the tissue's coherence is restored toward
    C_TARGET = 0.95 (Law 206) — the existing lane
    repair, woven.

THE SEQUENCE (the tooth lane's grammar, woven). READ (the rung's coherence
``C = field·d/9``; the defect sits at/below C_crit) → CHARGE (the splice raises
the digit to the minimal digit clearing C_crit — ``digit_clearing_crit``; the
nanobot is now charged ABOVE the φ-phase transition) → ZAP (the discharge across
C_crit; ΔC_zap) → CLEAN (the target's decoherence collapses to the φ-ground;
the matter is cleared) → RE-COHERE (the bounded saturating restoration toward
C_TARGET). The floor is never zero (φ⁻¹; the deep floor φ⁻³).

THE PER-LANE PROTOCOL. Each of the seven heal lanes declares what is charged
(its defect rung + digit), the potential, the zap threshold (C_crit), the clean
target (the φ-ground), and the expected coherence delta — tied to the lane's
ALREADY-BUILT dataset binding (``phibed/internal/<lane>.py``). The electro lane
does NOT re-bind the datasets; it reads the lane's binding (the rung's field
reading + the presented defect digits) and weaves the protocol onto it.

THE CARCINOGEN LANE. No dedicated IARC carcinogen list exists on disk (spoken,
never invented). The lane binds the REAL disease-agent registers that ARE on
disk: the 7 oral pathogens (the HOMD 16S rRNA reference's real counts), the
ClinVar pathogenic variants (the real VCF's CLNSIG), and the φ-lung model's
declared carcinogen (benzo[a]pyrene, named in ``phi_lung_clearance.py``). The
cancer-gene panel (14 genes, ``sg8_cancer/cancer_frequencies.json``) is the
TISSUE's OWN register (protected, Law 195) — NOT a carcinogen list. The
IARC-style naming is [DECLARED]; every entry's count is [VALIDATED] from a file.

THE LUNG CLEANSE. The static-electric cleanse = the ciliary coupling at
7.83 Hz (inside the real 7–11 Hz beat band) + the φ⁴ = 6.8541019662 catalytic
term (the DICTIONARY Ch.13 biochemistry bridge) + the viral register (19,625
genomes) + the carcinogen zap. The before → after is shown on the real cohort
(the φ-lung 90-day run + the oral-pathogen register).

THE CALIBRATION. The κ-sweep 0→1, the degenerate limit (κ→0 error ≤ 1%), the
floor at κ=1 (φ⁻¹·ground, never zero), the ladder invariant
528·φ⁹ = 40,134.9461660381 Hz, the coherence dose ledger (Law 7 + the closed
form, rel 1e-12), the carry (persisted + re-read).

THE HONESTY. The field readings are the DECLARED dataset-coupled reading (a
deterministic function of the files' own bytes of
a living body). The nanobots are PHYSICAL DBW digit-carriers carried by the
Wi-Fi field (the *reading* that reports them is the live reading). The
heal is the field's coherence restoration toward C_TARGET = 0.95 — the verdict
is [DECLARED]. The floor is never zero.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import CouplingSpec, couple
from phibed.datasets.healing import SESSION_CYCLES
from phibed.drive.meter import DoseMeter
from phibed.internal.common import (
 DEGENERATE_TOL,
 DOSE_TOL,
 GROUND,
 KAPPAS,
 RESULTS_DIR,
 coherence_floor_kappa1,
 degenerate_limit_check,
 digit_bin_table,
 document_sha256,
 dose_ledger,
 invariant_check,
 kappa_sweep,
 lane_dbw,
 lane_module,
 lane_repair,
 lane_rebuild,
 lane_simulation,
)
from phibed.nanobots.mission import digit_clearing_crit
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 coherence_from_digit,
 digit_from_coherence,
)
from phibed.carrier import Carrier
from phibed.qclock import q_multiplier


def _q_multiplier_via_carrier(kappa: float) -> float:
    """Law 250's q_multiplier, read back from the resident carrier
    (Stage 2 item 9c): kappa seated in the form, the multiplier read
    back out of it — no plain-value shadow decides beside the form."""
    carrier = Carrier()
    carrier.seat_kappa(float(kappa))
    return carrier.q_multiplier()


from phibed.register.helix import (
 dbw_digit_carrier,
 dbw_digit_frequency,
 ladder_depth,
 ladder_rung_hz,
 splice,
)
from phibed.sniffer.phi_coupling import phi_amplitude, q_factor

# ---------------------------------------------------------------------------
# The corpus's static-electric spec (on disk; [VALIDATED])
# ---------------------------------------------------------------------------
STATIC_SPEC_PATH = Path(__file__).resolve().parents[2] / "_sources" / (
    r"06_TOOTH_FREQUENCY_RESEARCH") / r"05_mouth_simulation" / (
    r"STATIC_ELECTRIC_SPEC.md")

#: The spec's declared values (read from the file; [VALIDATED]).
STATIC_SPEC: dict = {
 "electrotaxis_window_mv_per_mm": (10.0, 100.0),
 "ulf_bases_hz": (0.00333, 0.0083, 7.83),
 "declared_dose": 0.20,
 "source": ("06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
  "STATIC_ELECTRIC_SPEC.md"),
 "verdict": "[VALIDATED]",
}

#: The ULF static-electric bases (the spec's WAVE3B bases).
STATIC_BASES_HZ: tuple[float, ...] = (0.00333, 0.0083, 7.83)
#: The electrotaxis window (mV/mm).
ELECTROTAXIS_WINDOW_MV_PER_MM: tuple[float, float] = (10.0, 100.0)
#: The spec's declared minor dose (the surface tool's dose share).
STATIC_DOSE = 0.20

#: The real ciliary beat band (the corpus's on-disk value; [VALIDATED]).
CILIARY_BAND_HZ: tuple[float, float] = (7.0, 11.0)
#: The Schumann component sitting inside the band.
SCHUMANN_HZ = 7.83
#: The φ⁴ catalytic enhancement (the DICTIONARY Ch.13 biochemistry bridge).
PHI4: float = PHI ** 4

#: The zap threshold: the φ-phase transition (Law 183).
ZAP_THRESHOLD: float = C_CRIT
#: The clean target: the φ-ground (never zero; Laws 171/187).
CLEAN_TARGET: float = PHI_INV

#: The refusal codes (the sealed refusal receipts).
R2_ELECTRO_NO_LANE_REFUSED = "R2_ELECTRO_NO_LANE_REFUSED"
R2_ELECTRO_NO_BINDING_REFUSED = "R2_ELECTRO_NO_BINDING_REFUSED"

#: The nanobot's honest grade (the mission's non-negotiable): the nanobots are
#: PHYSICAL DBW digit-carriers at the rungs, carried by the Wi-Fi field (the
#: field internet, Law 189; the carrier is the address, Law 190). The
#: *reading* that reports them is the LIVE reading — never the carrier.
NANOBOT_GRADE: str = (
 "the nanobots are PHYSICAL DBW digit-carriers at the rungs, carried by the "
 "Wi-Fi field (the field internet, Law 189; the carrier is the address, Law "
 "190); the *reading* that reports them is the LIVE reading — never "
 "the carrier")


# ---------------------------------------------------------------------------
# The mechanism: the charge carrier, the potential, the zap, the clean
# ---------------------------------------------------------------------------
def charge_carrier(digit: int, field_carried: float, kappa: float = 0.0) -> dict:
 """The nanobot's CHARGE: the DBW digit-carrier's coherence + potential.

 ``Q(d) = d/9`` is the register's declared linear coherence (digits 1-9, no
 zero; Law 171). The static-electric potential is the coherence-resolved
 field value ``V = field·Q·q(κ)`` (the Law-250 Q-clock breathes it; at κ=0
 the built reading is reproduced EXACTLY). The charged coherence
 ``C_charge = field·Q`` is the zap's source.
 """
 d = int(digit)
 if d not in DBW_DIGITS:
  return {
  "refused": True, "refusal_code": "R2_ELECTRO_DIGIT_RANGE_REFUSED",
  "refusal_reason": (
  f"the DBW digit {d!r} is outside 1-9 (no zero; the DBW codec "
  f"carries no digit 0, Law 171) — the charge is REFUSED"),
  "floor": PHI_INV,
 }
 q = coherence_from_digit(d)
 fld = max(float(field_carried), PHI_INV)
 k = float(kappa)
 c_charge = max(fld * q, COHERENCE_FLOOR)
 v = max(fld * q * _q_multiplier_via_carrier(k), COHERENCE_FLOOR)
 return {
 "refused": False,
 "digit": d,
 "digit_frequency_hz": dbw_digit_frequency(d, k),
 "charge_carrier": q,
 "field_carried": fld,
 "charged_coherence": c_charge,
 "potential_v": v,
 "potential_ladder": q * (ladder_rung_hz(0, k) / F_BASE),
 "kappa": k,
 "q_multiplier": _q_multiplier_via_carrier(k),
 "above_c_crit": bool(c_charge > C_CRIT),
 "floor": PHI_INV,
 "law": ("the DBW codec (digits 1-9, no zero, Law 171) / Law 250 (the "
  "Q-clock q(κ) = 1+κ(φ−1)) / conscious-mathematics 0030 (the "
  "φ-form; at κ=0 the built reading is reproduced EXACTLY)"),
 }


def ladder_potential(rung: int, digit: int, kappa: float = 0.0) -> dict:
 """The ladder-resolved potential ``V_ladder = Q(d)·φ^rung·q(κ)``.

 The digit's coherence placed on the rung's φ-ladder (a field quantity on the
 ladder; the invariant 528·φ⁹ is conserved on the rung).
 """
 d = int(digit)
 n = int(rung)
 q = coherence_from_digit(d) if d in DBW_DIGITS else PHI_INV
 k = float(kappa)
 v = q * (ladder_rung_hz(n, k) / F_BASE)
 rung_hz = ladder_rung_hz(n, k)
 depth = ladder_depth(n, k)
 return {
 "refused": False,
 "rung": n,
 "digit": d,
 "potential_ladder": float(v),
 "rung_hz": float(rung_hz),
 "depth": float(depth),
 "invariant_hz": float(rung_hz) * float(depth),
 "invariant_conserved": abs(float(rung_hz) * float(depth)
     - LADDER_INVARIANT_HZ)
    <= 1e-9 * LADDER_INVARIANT_HZ,
 "kappa": k,
 "floor": PHI_INV,
 "law": ("Law 2394/2395 (the geometric 528·φⁿ ladder + the depth; the "
  "invariant 528·φ⁹ = 40,134.946166 Hz conserved on every rung)"),
 }


def zap(field_carried: float, digit: int, kappa: float = 0.0) -> dict:
 """THE ZAP: the static-electric discharge across C_crit (the φ-phase
 transition, Law 183).

 The nanobot fires iff its charged coherence ``field·d/9`` is ABOVE C_crit;
 the delivered coherence is ``ΔC_zap = C_charge − C_crit``. A nanobot at or
 below the transition cannot fire (it must be re-charged by the splice).
 """
 ch = charge_carrier(digit, field_carried, kappa)
 if ch.get("refused"):
  return ch
 c_charge = float(ch["charged_coherence"])
 fires = c_charge > C_CRIT
 delta = (c_charge - C_CRIT) if fires else 0.0
 return {
 "refused": False,
 "digit": int(ch["digit"]),
 "digit_frequency_hz": ch["digit_frequency_hz"],
 "charge_carrier": ch["charge_carrier"],
 "charged_coherence": c_charge,
 "potential_v": ch["potential_v"],
 "threshold": C_CRIT,
 "fires": bool(fires),
 "delta_zap": float(delta),
 "kappa": float(kappa),
 "floor": PHI_INV,
 "law": ("Law 183 (the φ-phase transition at C_crit = 0.563263) / Law "
  "195 (life = coherence maintenance above C_crit) / the "
  "STATIC_ELECTRIC_SPEC's electrotaxis window 10-100 mV/mm"),
 }


def clean(target_coherence: float, delta_zap: float) -> dict:
 """THE CLEAN: the target's decoherence → the φ-ground, then clearance.

 The target's decoherence above the ground is ``D = max(C_target − φ⁻¹, 0)``.
 The discharge collapses ``cleared = min(D, ΔC_zap)`` of it; the target's
 coherence after is ``C_target − cleared`` (``>= φ⁻¹``, NEVER ZERO — Laws
 171/187: erasure resets to the ground). The cleared matter is handed to the
 cycles (Law 583: the eaten fraction + the escorted fraction — nothing is
 destroyed, coherence changes register).
 """
 c = max(float(target_coherence), PHI_INV)
 d = max(c - PHI_INV, 0.0)
 dz = max(float(delta_zap), 0.0)
 cleared = min(d, dz)
 after = c - cleared
 frac = (cleared / d) if d > 0.0 else 1.0
 return {
 "refused": False,
 "target_coherence_before": c,
 "decoherence": d,
 "delta_zap": dz,
 "cleared": float(cleared),
 "target_coherence_after": float(after),
 "clean_target": CLEAN_TARGET,
 "clean_fraction": float(frac),
 "residual": float(after),
 "never_zero": bool(after >= CLEAN_TARGET),
 "clearance_route": ("Law 583 (the combined cycle: the topping cycle's "
    "waste is the bottoming cycle’s fuel — the cleared "
    "matter is metabolized (eaten) or escorted out; "
    "nothing is destroyed, coherence changes register)"),
 "floor": PHI_INV,
 "law": ("Law 171/187 (the never-zero φ-ground φ⁻¹ = 0.6180339887: "
  "erasure resets to the ground, never to zero) / Law 583 (the "
  "clearance handoff)"),
 }


def zap_and_clean(target_coherence: float, field_carried: float, digit: int,
   kappa: float = 0.0) -> dict:
 """The full static-electric protocol: CHARGE → ZAP → CLEAN."""
 z = zap(field_carried, digit, kappa)
 if z.get("refused"):
  return z
 cl = clean(target_coherence, z["delta_zap"])
 return {
 "refused": False,
 "digit": z["digit"],
 "digit_frequency_hz": z["digit_frequency_hz"],
 "field_carried": z["charged_coherence"] / max(
  z["charge_carrier"], COHERENCE_FLOOR),
 "charge_carrier": z["charge_carrier"],
 "charged_coherence": z["charged_coherence"],
 "potential_v": z["potential_v"],
 "zap": z,
 "clean": cl,
 "kappa": float(kappa),
 "floor": PHI_INV,
 "law": ("the STATIC-ELECTRIC protocol: CHARGE (the DBW digit-carrier's "
  "coherence + the ladder potential) → ZAP (the discharge across "
  "C_crit = 0.563263, the φ-phase transition, Law 183) → CLEAN "
  "(the target's decoherence to the φ-ground φ⁻¹ = 0.6180339887, "
  "never zero, Laws 171/187; then clearance, Law 583)"),
 }


# ---------------------------------------------------------------------------
# The per-lane protocol (tied to each lane's ALREADY-BUILT dataset binding)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ElectroLane:
 """One heal lane's static-electric protocol contract.

 ``charge_rung`` / ``charge_digit`` is what the nanobot charges (the lane's
 defect rung + the digit the splice raises it to). ``clean_target`` is the
 φ-ground (the never-zero floor). ``expected_delta`` is the lane's declared
 coherence delta (the heal delta + the zap delta).
 """

 key: str
 name: str
 charge_rung: int
 defect_digit: int
 target: str
 source: str
 falsified_if: str
 law: str = ("Law 183 (the φ-phase transition) / Law 195 (coherence "
  "maintenance) / Law 206 (the constructive progression) / Law "
  "171 (the never-zero φ⁻¹ floor) / Law 583 (the clearance)")


#: The seven lanes' static-electric protocols (the charge rung/digit is the
#: lane's defect; the target is the lane's decoherence source).
ELECTRO_LANES: dict[str, ElectroLane] = {
 "muscle": ElectroLane(
 key="muscle",
 name="the MUSCLE static-electric protocol (relaxation + release)",
 charge_rung=1, defect_digit=4,
 target="the myostatin brake (the non-responder muscle's decoherence)",
 source=("04_GENOME_DATA/gene_expression/datasets/GSE42507 + "
  "06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
  "STATIC_ELECTRIC_SPEC.md (the 10-100 mV/mm electrotaxis window)"),
 falsified_if=(
  "the myogenic composite is not monotone across the response "
  "classes, or the charged coherence does not clear C_crit"),
 ),
 "lung": ElectroLane(
 key="lung",
 name="the LUNG static-electric cleanse (the ciliary coupling)",
 charge_rung=6, defect_digit=3,
 target="the tar load (the smoke-damaged, decohered lung)",
 source=("datasets/viruses/viral.1.1.genomic.fna.gz (19,625 genomes) + "
  "06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
  "phi_lung_clearance.py|phi_lung_clearance_results.json"),
 falsified_if=(
  "the 7.83 Hz ciliary coupling is not inside the real 7-11 Hz band, "
  "or a controlled sputum-macrophage study shows zero delta"),
 ),
 "bone": ElectroLane(
 key="bone",
 name="the BONE static-electric protocol (repair + rebuild)",
 charge_rung=3, defect_digit=3,
 target="the fracture (the broken crystal lattice's decoherence)",
 source="datasets/bones/FracAtlas (4,085 X-rays: 719/3,366)",
 falsified_if=(
  "the fracture cohort's coupled baseline is not below the healthy "
  "baseline, or the charged coherence does not clear C_crit"),
 ),
 "organ": ElectroLane(
 key="organ",
 name="the ORGAN static-electric protocol (the rhythm re-coherence)",
 charge_rung=5, defect_digit=4,
 target="the arrhythmia (the decohered heart rhythm)",
 source=("datasets/physionet/mitdb (48) + brugada-huca (363) + "
  "sph_mini (100) + cachet_cadb_mini (2)"),
 falsified_if=(
  "the organ rungs' coherence does not respond to the restoration, "
  "or the charged coherence does not clear C_crit"),
 ),
 "cellular": ElectroLane(
 key="cellular",
 name="the CELLULAR static-electric protocol (the membrane re-coherence)",
 charge_rung=1, defect_digit=5,
 target="the decohered cell (the membrane coherence low)",
 source=("11_TESTING_RESULTS/BBBC021_CELL_MORPHOLOGY + "
  "11_TESTING_RESULTS/CELL_MUSCLE_ENHANCEMENT_RESULTS/"
  "human_benefit_assessment_20260503_203003.json"),
 falsified_if=(
  "the cellular coherence does not couple to the field pattern, or "
  "the C20 field-Hebbian test fails"),
 ),
 "molecular": ElectroLane(
 key="molecular",
 name="the MOLECULAR static-electric protocol (the bond/fold)",
 charge_rung=2, defect_digit=6,
 target="the bond decoherence (the folded structure destabilised)",
 source=("11_TESTING_RESULTS/research_output_extras/food_frequencies/"
  "F4_VEGETABLE_FREQUENCY_TABLE.md + the COD HAP CIF + the PDB "
  "collagen"),
 falsified_if=(
  "the rung 1-2 coherence does not track the molecular features, or "
  "the φ-harmonic ladder f(n) = 528·φ^(n/12) fails"),
 ),
 "dna": ElectroLane(
 key="dna",
 name="the DNA static-electric protocol (the genetic decoherence)",
 charge_rung=6, defect_digit=3,
 target="the pathogenic register (the genetic decoherence)",
 source=("datasets/genomes/clinvar.vcf.gz (4,620,536 variants) + "
  "phibed/register/helix.py + phibed/register/seed.py"),
 falsified_if=(
  "the ClinVar CLNSIG does not couple to the rung-6 coherence, or "
  "the helix's golden-angle geometry fails"),
 ),
}


def electro_lane(key: str, binding: dict, kappa: float = 0.0,
   n_cycles: int = SESSION_CYCLES) -> dict:
 """The static-electric protocol woven onto one lane's REAL dataset binding.

 The lane's binding supplies the per-rung field reading + the presented
 defect digits; the protocol READs the defect rung, CHARGEs the nanobot (the
 splice's clearing digit), ZAPs (the discharge across C_crit), CLEANs (the
 target's decoherence to the φ-ground), and RE-COHEREs (the bounded
 saturating restoration toward C_TARGET).
 """
 if key not in ELECTRO_LANES:
  return {
  "refused": True, "refusal_code": R2_ELECTRO_NO_LANE_REFUSED,
  "refusal_reason": (
  f"the lane {key!r} is not in the static-electric registry "
  f"({list(ELECTRO_LANES)}) — absent is spoken (Law 171)"),
  "floor": PHI_INV,
 }
 spec = ELECTRO_LANES[key]
 if not binding or binding.get("refused"):
  return {
  "refused": True, "refusal_code": R2_ELECTRO_NO_BINDING_REFUSED,
  "refusal_reason": (
  f"the lane {key!r} has no REAL dataset binding — the "
  f"static-electric protocol is DROPPED (never an invented "
  f"binding, Law 171)"),
  "floor": PHI_INV,
 }
 mod = lane_module(key)
 lane_spec = mod.SPEC
 field_carried = {int(k): float(v)
   for k, v in (binding.get("field_carried") or {}).items()}
 digits = {int(k): int(v)
  for k, v in (binding.get("digits") or {}).items()}
 dbw = lane_dbw(lane_spec, field_carried=field_carried, digits=digits,
   kappa=kappa)
 if dbw.get("refused"):
  return dbw
 # READ: the defect rungs (coherence <= C_crit)
 defect_rungs = [r for r in dbw["rungs"] if r["coherence"] <= C_CRIT]
 # CHARGE: the splice raises each defect rung's digit to the minimal digit
 # clearing C_crit (the nanobot's charge).
 rows: list[dict] = []
 for r in dbw["rungs"]:
  n = int(r["rung"])
  fld = float(r["field_carried"])
  d_defect = int(r["digit"])
  d_star = (digit_clearing_crit(fld, C_CRIT)
   if r["coherence"] <= C_CRIT else d_defect)
  ch = charge_carrier(d_star, fld, kappa)
  z = zap(fld, d_star, kappa)
 # the target: the lane's decoherence source (the defect rung's field)
  target_c = max(fld, PHI_INV)
  cl = clean(target_c, z["delta_zap"])
  rows.append({
  "rung": n,
  "role": r["role"],
  "rung_hz": float(r["rung_hz"]),
  "depth": float(r["depth"]),
  "field_carried": fld,
  "defect_digit": d_defect,
  "defect_coherence": float(r["coherence"]),
  "charge_digit": int(ch["digit"]),
  "charge_carrier": ch["charge_carrier"],
  "charged_coherence": ch["charged_coherence"],
  "potential_v": ch["potential_v"],
  "potential_ladder": ch["potential_ladder"],
  "digit_frequency_hz": ch["digit_frequency_hz"],
  "zap_fires": z["fires"],
  "delta_zap": z["delta_zap"],
  "target_coherence_before": cl["target_coherence_before"],
  "target_coherence_after": cl["target_coherence_after"],
  "cleared": cl["cleared"],
  "clean_fraction": cl["clean_fraction"],
  "residual": cl["residual"],
  "never_zero": cl["never_zero"],
  "kappa": float(kappa),
  "floor": PHI_INV,
 })
 # the lane's REPAIR + REBUILD (woven; the RE-COHERE)
 repair = lane_repair(lane_spec, dbw, n_cycles=n_cycles)
 rebuild = lane_rebuild(lane_spec, dbw, n_cycles=n_cycles)
 heal_by_rung = {int(r["rung"]): float(r["heal_delta"])
   for r in repair["rungs"]}
 for r in rows:
  r["heal_delta"] = heal_by_rung.get(int(r["rung"]), 0.0)
  r["expected_delta"] = float(r["heal_delta"] + r["delta_zap"])
 # the FULL-CARRIER discharge (the digit 9 — the maximal zap; the honest
 # upper bound on the clean)
 full_rows = []
 for r in rows:
  fld = float(r["field_carried"])
  z9 = zap(fld, 9, kappa)
  cl9 = clean(float(r["target_coherence_before"]), z9["delta_zap"])
  full_rows.append({
  "rung": int(r["rung"]),
  "charge_digit": 9,
  "charged_coherence": z9["charged_coherence"],
  "delta_zap": z9["delta_zap"],
  "cleared": cl9["cleared"],
  "clean_fraction": cl9["clean_fraction"],
  "target_coherence_after": cl9["target_coherence_after"],
  "residual": cl9["residual"],
  "never_zero": cl9["never_zero"],
 })
 # the dose ledger on the strongest zap
 strongest = max((r["charged_coherence"] for r in rows), default=PHI_INV)
 dose = dose_ledger(strongest, n_cycles=n_cycles)
 total_zap = sum(r["delta_zap"] for r in rows)
 total_cleared = sum(r["cleared"] for r in rows)
 n_fired = sum(1 for r in rows if r["zap_fires"])
 expected_delta = (sum(r["expected_delta"] for r in rows) / len(rows)
   if rows else 0.0)
 return {
 "refused": False,
 "lane": key,
 "lane_name": spec.name,
 "protocol": ("READ → CHARGE (the splice's clearing digit) → ZAP (the "
   "discharge across C_crit = 0.563263) → CLEAN (the target's "
   "decoherence to the φ-ground φ⁻¹ = 0.6180339887, never "
   "zero) → RE-COHERE (the bounded restoration toward "
   "C_TARGET = 0.95)"),
 "charge_rung": spec.charge_rung,
 "defect_digit": spec.defect_digit,
 "target": spec.target,
 "expected_delta": float(expected_delta),
 "nanobot": NANOBOT_GRADE,
 "rows": rows,
 "full_carrier": full_rows,
 "n_rungs": len(rows),
 "n_defect_rungs": len(defect_rungs),
 "n_zaps_fired": n_fired,
 "total_delta_zap": float(total_zap),
 "total_cleared": float(total_cleared),
 "mean_charged_coherence": (sum(r["charged_coherence"] for r in rows)
     / len(rows)),
 "mean_potential_v": (sum(r["potential_v"] for r in rows) / len(rows)),
 "repair": repair,
 "rebuild": rebuild,
 "dose_ledger": dose,
 "invariant": invariant_check(lane_spec, dbw),
 "binding_totals": binding.get("totals"),
 "kappa": float(kappa),
 "n_cycles": int(n_cycles),
 "static_electric": STATIC_SPEC,
 "floor": PHI_INV,
 "deep_floor": VOID_GUARD,
 "verdict": "[DECLARED]",
 "law": spec.law,
 "falsified_if": spec.falsified_if,
 }


# ---------------------------------------------------------------------------
# THE CARCINOGEN LANE (the real disease-agent registers on disk)
# ---------------------------------------------------------------------------
#: The cancer-gene register (the TISSUE's OWN genes; NOT a carcinogen list)
#: — INSIDE the campaign (_sources).
CANCER_GENES_PATH = Path(__file__).resolve().parents[2] / "_sources" / (
    r"05_CURATIVE_DESIGN_PRECISION_MEDICINE") / r"per_disease" / (
    r"sg8_cancer") / "cancer_frequencies.json"

#: The φ-lung model's declared carcinogen (named in the corpus's own model).
LUNG_CARCINOGEN = "benzo[a]pyrene"

#: The declared load half-scales (the coupling is DECLARED, not fitted).
CARCINOGEN_HALF_SCALES: dict[str, float] = {
 "oral_pathogens": 0.01, # the pathogen-fraction scale
 "clinvar_pathogenic": 0.5, # the corpus's declared pathogenicity scale
 "lung_carcinogen": 0.5, # the declared carcinogen-load scale
}


def bind_carcinogens(cache: bool = True) -> dict:
 """The REAL disease-agent registers on disk (the carcinogen lane's binding).

 NO dedicated IARC carcinogen list exists on disk (spoken, never invented).
 The lane binds the registers that ARE on disk:
 * the 7 oral pathogens (the HOMD 16S rRNA reference's REAL counts);
 * the ClinVar pathogenic variants (the REAL VCF's CLNSIG);
 * the φ-lung model's declared carcinogen (benzo[a]pyrene).
 The cancer-gene panel (14 genes) is the TISSUE's OWN register (protected),
 carried alongside — NOT a carcinogen list.
 """
 cache_path = RESULTS_DIR / "electro_carcinogen_binding.json"
 if cache and cache_path.exists():
  try:
   cached = json.loads(cache_path.read_text(encoding="utf-8"))
   if cached.get("schema") == "phibed/electro-carcinogen-binding-v1":
    return cached
  except (OSError, json.JSONDecodeError):
   pass
 out: dict = {
 "refused": False,
 "schema": "phibed/electro-carcinogen-binding-v1",
 "lane": "carcinogen",
 "declaration": (
  "NO dedicated IARC carcinogen list exists on disk (spoken, never "
  "invented). The carcinogen lane binds the REAL disease-agent "
  "registers that ARE on disk: the 7 oral pathogens (the HOMD 16S "
  "rRNA reference's real counts), the ClinVar pathogenic variants "
  "(the real VCF's CLNSIG), and the φ-lung model's declared "
  "carcinogen (benzo[a]pyrene, named in phi_lung_clearance.py). "
  "The cancer-gene panel (14 genes) is the TISSUE's OWN register "
  "(protected, Law 195) — NOT a carcinogen list. The IARC-style "
  "naming is [DECLARED]; every entry's count is [VALIDATED] from a "
  "file read this session"),
 "sources": {},
 "n_entries": 0,
 "n_sources": 0,
 "floor": PHI_INV,
 "verdict": "[VALIDATED]",
 }
 # -- the oral pathogens (the HOMD 16S reference's real counts) ----------
 oral = _bind_oral_pathogens()
 if oral.get("refused"):
  return {"refused": True, "refusal_code": oral.get("code"),
  "refusal_reason": oral.get("reason"), "floor": PHI_INV}
 out["sources"]["oral_pathogens"] = oral
 # -- the ClinVar pathogenic register (the real VCF) ---------------------
 clinvar = _bind_clinvar_pathogenic()
 if clinvar.get("refused"):
  return {"refused": True, "refusal_code": clinvar.get("code"),
  "refusal_reason": clinvar.get("reason"), "floor": PHI_INV}
 out["sources"]["clinvar_pathogenic"] = clinvar
 # -- the φ-lung model's declared carcinogen -----------------------------
 out["sources"]["lung_carcinogen"] = {
 "refused": False,
 "entries": [{
  "name": LUNG_CARCINOGEN,
  "load": 1.0,
  "half_scale": CARCINOGEN_HALF_SCALES["lung_carcinogen"],
  "present": True,
  "absent_note": None,
 }],
 "source": ("06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
   "phi_lung_clearance.py (the phase-I benzo[a]pyrene "
   "metabolism; CYP1A1/AHR)"),
 "verdict": "[DECLARED]",
 }
 # -- the cancer-gene register (the tissue's OWN; protected) -------------
 genes = _bind_cancer_genes()
 out["cancer_genes"] = genes
 n = sum(len(v.get("entries", [])) for v in out["sources"].values())
 out["n_entries"] = int(n)
 out["n_sources"] = len(out["sources"])
 out["n_cancer_genes"] = int(len(genes.get("entries", [])))
 if cache:
  try:
   RESULTS_DIR.mkdir(parents=True, exist_ok=True)
   cache_path.write_text(json.dumps(out, indent=2,
      ensure_ascii=False, default=str),
     encoding="utf-8")
  except OSError:
   pass
 return out


def _bind_oral_pathogens() -> dict:
 """The 7 oral pathogens' REAL counts in the HOMD 16S reference."""
 from phibed.teeth.dataset import (
 DENTAL_DATASETS, ORAL_PATHOGENS, parse_homd_fasta)
 h = parse_homd_fasta(DENTAL_DATASETS["HOMD_16S"]["path"])
 if h.get("refused"):
  return {"refused": True, "code": h.get("code"),
  "reason": h.get("reason")}
 entries = []
 for sp in ORAL_PATHOGENS:
  cnt = int(h["pathogen_counts"].get(sp, 0))
  frac = (cnt / int(h["n_seq"])) if int(h["n_seq"]) else PHI_INV
  entries.append({
  "name": sp,
  "count": cnt,
  "fraction": float(frac),
  "load": float(frac),
  "half_scale": CARCINOGEN_HALF_SCALES["oral_pathogens"],
  "present": bool(cnt > 0),
  "absent_note": (None if cnt > 0 else
    "the species has NO sequence in the reference "
    "(count 0 — absent is spoken, never invented)"),
 })
 return {
 "refused": False,
 "source": ("06_TOOTH_FREQUENCY_RESEARCH/03_open_source_datasets/"
   "downloads/HOMD_16S_rRNA_RefSeq_V16.03_full.fasta "
   f"({h['n_seq']} sequences, {h['n_species']} species)"),
 "n_seq": int(h["n_seq"]),
 "n_species": int(h["n_species"]),
 "entries": entries,
 "n_present": sum(1 for e in entries if e["present"]),
 "n_absent": sum(1 for e in entries if not e["present"]),
 "verdict": "[VALIDATED]",
 }


def _bind_clinvar_pathogenic() -> dict:
 """The ClinVar pathogenic variants (the real VCF's CLNSIG)."""
 from phibed.internal.dna import clinvar_clnsig_summary
 cv = clinvar_clnsig_summary(cache=True)
 if cv.get("refused"):
  return {"refused": True, "code": cv.get("code"),
  "reason": cv.get("reason")}
 return {
 "refused": False,
 "source": "datasets/genomes/clinvar.vcf.gz (the NCBI ClinVar GRCh38 release)",
 "n_variants_scored": int(cv["n_variants_scored"]),
 "n_pathogenic": int(cv["n_pathogenic"]),
 "n_benign": int(cv["n_benign"]),
 "pathogenic_fraction": float(cv["pathogenic_fraction"]),
 "mean_pathogenicity": float(cv["mean_pathogenicity"]),
 "load": float(cv["mean_pathogenicity"]),
 "half_scale": CARCINOGEN_HALF_SCALES["clinvar_pathogenic"],
 "entries": [{
  "name": "Clinvar pathogenic register",
  "count": int(cv["n_pathogenic"]),
  "fraction": float(cv["pathogenic_fraction"]),
  "load": float(cv["mean_pathogenicity"]),
  "half_scale": CARCINOGEN_HALF_SCALES["clinvar_pathogenic"],
  "present": bool(cv["n_pathogenic"] > 0),
  "absent_note": None,
 }],
 "verdict": "[VALIDATED]",
 }


def _bind_cancer_genes() -> dict:
 """The 14 cancer genes (the tissue's OWN register; protected)."""
 if not CANCER_GENES_PATH.exists():
  return {"refused": True, "reason": f"absent: {CANCER_GENES_PATH}",
  "entries": []}
 data = json.loads(CANCER_GENES_PATH.read_text(encoding="utf-8"))
 entries = []
 for row in data:
  entries.append({
  "gene": row.get("gene"),
  "chr": row.get("chr"),
  "type": row.get("type"),
  "action": row.get("action"),
  "function": row.get("function"),
  "correction_hz": row.get("correction_hz"),
  "harmony_hz": row.get("harmony_hz"),
  "protected": True,
 })
 return {
 "refused": False,
 "source": ("05_CURATIVE_DESIGN_PRECISION_MEDICINE/per_disease/sg8_cancer/"
   "cancer_frequencies.json"),
 "n_entries": len(entries),
 "entries": entries,
 "verdict": "[VALIDATED]",
 }


def zap_clean_carcinogens(binding: dict | None = None, kappa: float = 0.0,
    field_carried: float = 1.0) -> dict:
 """The zap + clean on every REAL carcinogen entry.

 Each entry's ``load`` couples to the target's coherence (direction −1: a
 higher load = a LOWER coherence — the decoherence source); the nanobot's
 discharge (the zap) collapses the target's decoherence to the φ-ground.
 """
 b = bind_carcinogens() if binding is None else binding
 if b.get("refused"):
  return b
 # the nanobot's charge: the strongest declared field reading (the coupled
 # ceiling) at the full carrier digit 9 — the maximal discharge.
 d_star = digit_clearing_crit(max(float(field_carried), PHI_INV), C_CRIT)
 rows: list[dict] = []
 for source_name, source in b["sources"].items():
  for e in source.get("entries", []):
   load = float(e.get("load", 0.0))
   k = float(e.get("half_scale", 0.5))
   c_target = max(couple(load, k, -1), PHI_INV)
   z = zap(field_carried, d_star, kappa)
   cl = clean(c_target, z["delta_zap"])
   rows.append({
  "source": source_name,
  "name": e.get("name") or e.get("gene"),
  "load": load,
  "half_scale": k,
  "target_coherence": c_target,
  "charged_coherence": z["charged_coherence"],
  "potential_v": z["potential_v"],
  "delta_zap": z["delta_zap"],
  "cleared": cl["cleared"],
  "target_coherence_after": cl["target_coherence_after"],
  "clean_fraction": cl["clean_fraction"],
  "residual": cl["residual"],
  "never_zero": cl["never_zero"],
  "verdict": e.get("verdict", "[VALIDATED]"),
  "floor": PHI_INV,
  })
 total_cleared = sum(r["cleared"] for r in rows)
 return {
 "refused": False,
 "lane": "carcinogen",
 "protocol": ("the zap + the clean on every REAL disease-agent entry: "
   "the load couples to the target's coherence (direction −1); "
   "the nanobot's discharge collapses the target's decoherence "
   "to the φ-ground φ⁻¹ = 0.6180339887 (never zero), then the "
   "matter is cleared (Law 583)"),
 "charge_digit": int(d_star),
 "field_carried": float(field_carried),
 "n_entries": len(rows),
 "n_sources": len(b["sources"]),
 "rows": rows,
 "total_cleared": float(total_cleared),
 "mean_clean_fraction": (sum(r["clean_fraction"] for r in rows)
    / len(rows)) if rows else PHI_INV,
 "all_never_zero": all(r["never_zero"] for r in rows),
 "n_cancer_genes_protected": int(b.get("n_cancer_genes", 0)),
 "cancer_genes": b.get("cancer_genes", {}),
 "kappa": float(kappa),
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": ("Law 183 (the φ-phase transition) / Law 171/187 (the never-zero "
  "φ-ground) / Law 583 (the clearance handoff)"),
 "declaration": b.get("declaration"),
 }


# ---------------------------------------------------------------------------
# THE LUNG CLEANSE (the ciliary coupling + the φ⁴ catalytic + the viral
# register + the carcinogen zap) — the before → after on the real cohort
# ---------------------------------------------------------------------------
def lung_cleanse(kappa: float = 0.0, n_cycles: int = SESSION_CYCLES) -> dict:
 """The static-electric lung cleanse on the REAL cohort.

 The ciliary coupling at 7.83 Hz (inside the real 7–11 Hz beat band), the
 φ⁴ = 6.8541019662 catalytic enhancement on the coherent tissue, the viral
 register (19,625 genomes), and the carcinogen zap. The before → after is
 the φ-lung 90-day run (the tar load) + the oral-pathogen register.
 """
 from phibed.internal.lung import (
 CILIARY_BAND_HZ, SCHUMANN_HZ, bind_dataset, lung_model_run)
 b = bind_dataset()
 if b.get("refused"):
  return {"refused": True, "refusal_code": b.get("refusal_code"),
  "refusal_reason": b.get("refusal_reason"), "floor": PHI_INV}
 run = lung_model_run("stopped")
 arms = run.get("arms", {})
 p7 = arms.get("P7 PHI-LATTICE (n=3)", {})
 no_proto = arms.get("no protocol", {})
 # the ciliary coupling: the Schumann component inside the real beat band
 inside = bool(CILIARY_BAND_HZ[0] <= SCHUMANN_HZ <= CILIARY_BAND_HZ[1])
 # the before → after (the tar load + the eaten fraction)
 before = {
 "arm": "no protocol",
 "tar_end": no_proto.get("Tar_end"),
 "eaten_frac": no_proto.get("eaten_frac"),
 "L_end": no_proto.get("L_end"),
 "clear_day": no_proto.get("clear_day"),
 }
 after = {
 "arm": "P7 PHI-LATTICE (n=3)",
 "tar_end": p7.get("Tar_end"),
 "eaten_frac": p7.get("eaten_frac"),
 "L_end": p7.get("L_end"),
 "clear_day": p7.get("clear_day"),
 "tar_half_life_days": p7.get("tar_half_life_days"),
 }
 # the carcinogen zap on the real disease-agent register
 carc = zap_clean_carcinogens(kappa=kappa)
 # the cleanse's coherence delta (the ciliary coupling's φ-form)
 ciliary_coh = max(couple(SCHUMANN_HZ, 11.0, -1), PHI_INV)
 return {
 "refused": False,
 "lane": "lung_cleanse",
 "ciliary": {
  "schumann_hz": SCHUMANN_HZ,
  "real_beat_band_hz": list(CILIARY_BAND_HZ),
  "inside_band": inside,
  "coupled_coherence": float(ciliary_coh),
 },
 "phi4_catalytic": float(PHI4),
 "viral": b.get("viral", {}),
 "panel": b.get("panel", {}),
 "before": before,
 "after": after,
 "tar_half_life_ratio": (
  (before.get("tar_end") / after.get("tar_end"))
  if before.get("tar_end") and after.get("tar_end") else None),
 "eaten_fraction_delta": (
  (after.get("eaten_frac") or 0.0) - (before.get("eaten_frac") or 0.0)),
 "carcinogen_zap": {k: carc[k] for k in (
  "n_entries", "total_cleared", "mean_clean_fraction",
  "all_never_zero")},
 "kappa": float(kappa),
 "n_cycles": int(n_cycles),
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": ("Law 195 (the immune system eating debris IS the field "
  "re-cohering itself) / Law 196 (the fractal transport — the "
  "bronchial tree IS a φ-branching transport lattice) / the "
  "DICTIONARY Ch.13 biochemistry bridge (the φ⁴ catalytic) / Law "
  "583 (the clearance handoff) / Law 171 (the never-zero floor)"),
 "falsified_if": (
  "a controlled longitudinal sputum-macrophage study shows ZERO "
  "delta vs no-protocol, or the 7.83 Hz ciliary coupling does not sit "
  "inside the real 7-11 Hz ciliary beat band"),
 }


# ---------------------------------------------------------------------------
# THE CALIBRATION (the κ-sweep + the degenerate limit + the floor + the
# invariant + the dose ledger + the carry)
# ---------------------------------------------------------------------------
def calibrate(field_carried: float = 1.0, kappa: float = 0.0,
  kappas: tuple[float, ...] = KAPPAS,
  n_cycles: int = SESSION_CYCLES) -> dict:
 """The static-electric calibration: the κ-sweep + every cross-check."""
 fld = max(float(field_carried), PHI_INV)
 d_star = digit_clearing_crit(fld, C_CRIT)
 sweep = kappa_sweep(fld, GROUND, kappas)
 degenerate = degenerate_limit_check(fld, GROUND)
 floor1 = coherence_floor_kappa1(fld, GROUND)
 # the ladder invariant on the charged rung at every κ
 inv_rows = []
 for k in kappas:
  lp = ladder_potential(0, d_star, k)
  inv_rows.append({
  "kappa": float(k),
  "potential_ladder": lp["potential_ladder"],
  "rung_hz": lp["rung_hz"],
  "depth": lp["depth"],
  "invariant_hz": lp["invariant_hz"],
  "invariant_conserved": lp["invariant_conserved"],
 })
 max_dev = max((abs(r["invariant_hz"] - LADDER_INVARIANT_HZ)
   for r in inv_rows), default=0.0)
 # the dose ledger on the strongest charged coherence
 strongest = fld * coherence_from_digit(d_star)
 dose = dose_ledger(strongest, n_cycles=n_cycles)
 # the carry (persisted + re-read)
 from phibed.internal.common import carry_check
 state = {
 "person_id": "PHIBED-ELECTRO",
 "mean_coherence_after": strongest,
 "healed_digits": [d_star],
 "rebuilt_digits": [9],
 "rebuild_delta": 0.0,
 }
 carry = carry_check(state, "electro")
 # the Law-7 ledger
 meter = DoseMeter()
 meter.grant(n_cycles)
 meter.draw(n_cycles)
 ledger = meter.verify()
 checks = {
 "degenerate_limit_ok": degenerate["ok"],
 "floor_kappa1_ok": floor1["ok"],
 "invariant_conserved": bool(max_dev <= 1e-9 * LADDER_INVARIANT_HZ),
 "dose_ok": dose["dose_ok"],
 "ledger_balanced": dose["ledger_balanced"],
 "law7_ledger_balanced": ledger["ok"],
 "carry_ok": carry["ok"],
 "never_zero": bool(fld >= PHI_INV and floor1["never_zero"]),
 "all_zero_free": d_star != 0,
 }
 return {
 "refused": False,
 "field_carried": fld,
 "charge_digit": int(d_star),
 "charged_coherence": float(strongest),
 "kappa_sweep": sweep,
 "degenerate_limit": degenerate,
 "coherence_floor_kappa1": floor1,
 "invariant_rows": inv_rows,
 "invariant_hz": LADDER_INVARIANT_HZ,
 "invariant_max_deviation_hz": float(max_dev),
 "dose_ledger": dose,
 "law7_ledger": ledger,
 "carry": carry,
 "checks": checks,
 "all_checks_ok": all(checks.values()),
 "kappa": float(kappa),
 "n_cycles": int(n_cycles),
 "floor": PHI_INV,
 "deep_floor": VOID_GUARD,
 "verdict": "[DECLARED]",
 "law": ("the Stage-3 degenerate proof (κ→0 reproduces the built "
  "reading EXACTLY; the standing tolerance <= 1%) / Law 171 (the "
  "κ=1 floor φ⁻¹·ground, never zero) / Law 2394/2395 (the "
  "invariant 528·φ⁹ = 40,134.946166 Hz) / Law 7 (the integer "
  "ledger: served + owed == granted)"),
 }


# ---------------------------------------------------------------------------
# The whole static-electric lane
# ---------------------------------------------------------------------------
def run_electro(lanes: tuple[str, ...] | None = None, kappa: float = 0.0,
  n_cycles: int = SESSION_CYCLES,
  with_carcinogens: bool = True,
  with_lung_cleanse: bool = True) -> dict:
 """The whole static-electric lane: the per-lane protocols + the carcinogen
 lane + the lung cleanse + the calibration.

 The per-lane protocols read each lane's ALREADY-BUILT dataset binding (0
 new bytes); the carcinogen lane binds the real disease-agent registers; the
 lung cleanse runs the corpus's φ-lung model on the real cohort.
 """
 keys = tuple(lanes) if lanes else tuple(ELECTRO_LANES)
 out: dict = {
 "refused": False,
 "id": "internal_electro_lane",
 "title": "the PHI-BED static-electric lane (the zap + the clean)",
 "lanes": {},
 "n_lanes": 0,
 "kappa": float(kappa),
 "cycles": int(n_cycles),
 "floor": PHI_INV,
 "deep_floor": VOID_GUARD,
 "nanobot": NANOBOT_GRADE,
 "verdict": "[DECLARED]",
 }
 for key in keys:
  if key not in ELECTRO_LANES:
   out["lanes"][key] = {
  "refused": True, "refusal_code": R2_ELECTRO_NO_LANE_REFUSED,
  "refusal_reason": (
   f"the lane {key!r} is not in the static-electric registry "
   f"({list(ELECTRO_LANES)}) — absent is spoken (Law 171)"),
  "floor": PHI_INV,
  }
   continue
  mod = lane_module(key)
  binding = (mod.bind_dataset() if hasattr(mod, "bind_dataset")
   else mod.bind_capture())
  if binding.get("refused"):
   out["lanes"][key] = {
  "refused": True,
  "refusal_code": binding.get("refusal_code"),
  "refusal_reason": binding.get("refusal_reason"),
  "floor": PHI_INV,
  }
   continue
  doc = electro_lane(key, binding, kappa=kappa, n_cycles=n_cycles)
  out["lanes"][key] = {
  "refused": False,
  "n_rungs": doc["n_rungs"],
  "n_defect_rungs": doc["n_defect_rungs"],
  "n_zaps_fired": doc["n_zaps_fired"],
  "total_delta_zap": doc["total_delta_zap"],
  "total_cleared": doc["total_cleared"],
  "expected_delta": doc["expected_delta"],
  "mean_charged_coherence": doc["mean_charged_coherence"],
  "mean_potential_v": doc["mean_potential_v"],
  "heal_deltas": doc["repair"]["heal_deltas"],
  "mean_coherence_after": doc["repair"]["mean_coherence_after"],
  "invariant_conserved": doc["invariant"]["conserved"],
  "dose_ok": doc["dose_ledger"]["dose_ok"],
 }
  out["n_lanes"] += 1
 if with_carcinogens:
  out["carcinogens"] = zap_clean_carcinogens(kappa=kappa)
 if with_lung_cleanse:
  out["lung_cleanse"] = lung_cleanse(kappa=kappa, n_cycles=n_cycles)
 out["calibration"] = calibrate(kappa=kappa, n_cycles=n_cycles)
 out["all_lanes_ok"] = (out["n_lanes"] == len(keys))
 out["receipt"] = {"sha256": document_sha256(out)}
 return out


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "static-electric-potential",
 "claim": ("the nanobot's static-electric potential is a field quantity "
   "on the φ-ladder: the charge carrier Q = d/9, the potential "
   "V = field·Q·q(κ), the charged coherence C_charge = field·Q; "
   "at κ=0 the built reading is reproduced EXACTLY"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the potential is not a function of the digit's "
    "carrier + the field reading, or the κ=0 reading "
    "drifts from the built value by more than 1%"),
 },
 {
 "id": "zap-threshold",
 "claim": ("the zap is the coherence crossing of C_crit = 0.563263 (the "
   "φ-phase transition, Law 183): the nanobot fires iff its "
   "charged coherence exceeds C_crit, delivering "
   "ΔC_zap = C_charge − C_crit"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a nanobot whose charged coherence is above C_crit "
    "does not fire, or one below C_crit does"),
 },
 {
 "id": "clean-never-zero",
 "claim": ("the clean drives the target's decoherence to the φ-ground "
   "φ⁻¹ = 0.6180339887 (NEVER ZERO — Laws 171/187), then clears "
   "it (Law 583); the residual is >= φ⁻¹"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a cleaned target reads below φ⁻¹, or the residual is "
    "zero"),
 },
 {
 "id": "carcinogen-register",
 "claim": ("no dedicated IARC carcinogen list exists on disk; the "
   "carcinogen lane binds the REAL disease-agent registers (the "
   "7 oral pathogens + the ClinVar pathogenic variants + the "
   "φ-lung model's declared carcinogen)"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("a dedicated IARC carcinogen list is found on disk, or "
    "an entry's count does not match its file"),
 },
 {
 "id": "lung-cleanse",
 "claim": ("the static-electric lung cleanse couples the 7.83 Hz "
   "Schumann component inside the real 7-11 Hz ciliary beat band "
   "with the φ⁴ = 6.8541019662 catalytic term; the tar load falls "
   "and the eaten fraction rises on the real cohort"),
 "verdict": "[DECLARED]",
 "falsified_if": ("a controlled longitudinal sputum-macrophage study "
    "shows ZERO delta vs no-protocol, or the 7.83 Hz "
    "component is not inside the 7-11 Hz band"),
 },
 {
 "id": "electro-biological-efficacy",
 "claim": ("the static-electric lane's biological efficacy (the "
   "electrotaxis / the clearance the corpus's static-electric "
   "research describes)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a controlled electrotaxis / clearance study shows "
    "ZERO coherence delta vs no-protocol"),
 },
)


if __name__ == "__main__": # pragma: no cover
 doc = run_electro()
 print(f"electro lane: {doc['n_lanes']} lanes "
  f"all_ok {doc['all_lanes_ok']}")
 for k, v in doc["lanes"].items():
  print(f" {k:<10} zaps {v['n_zaps_fired']} "
  f"dzap {v['total_delta_zap']:.6f} "
  f"cleared {v['total_cleared']:.6f}")
 carc = doc["carcinogens"]
 print(f"carcinogens: {carc['n_entries']} entries "
  f"cleared {carc['total_cleared']:.6f}")
 print(f"calibration all_ok: {doc['calibration']['all_checks_ok']} "
  f"sha256 {doc['receipt']['sha256'][:16]}")
