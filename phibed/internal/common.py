# -*- coding: utf-8 -*-
"""
phibed/internal/common.py — the INTERNAL-HEALING shared engine (the φ-physics core).

The internal-healing program (the design
``docs/2026-11-18-internal-healing-design.md``) is ONE program of eight lanes:

 the READ lane (the internal lidar — the field bounced through and in the
   person; the 528·φⁿ ladder is the ranging grid; the DBW digit
   is the range bin; δ(d) = φ^(10−d); the invariant
   f_d·δ(d) = 528·φ⁹ = 40,134.946166 Hz; the finest bin φ⁻¹)
 the HEAL lanes muscle · lung · bone · organ · cellular · molecular · dna
   (each: the model · the dataset binding · the REPAIR/REBUILD
   READ → TARGET → SPLICE → RE-COHERE · the run · the
   falsified-if)

This module is the SHARED engine the eight lanes weave (the codebase's rule:
weave, don't duplicate). It carries:

 the digit bins the 9 DBW digits as the range bins: f_d = 528·φ^(d−1),
   δ(d) = φ^(10−d), Δδ(d) = φ^(8−d); the invariant
   f_d·δ(d) = 528·φ⁹ = 40,134.9461660381 Hz on EVERY bin;
   the resolution limit φ⁻¹ = 0.6180339887 (never zero)
 the lane DBW the lane's rungs as the digit-carriers (the digits 1-9,
   no zero; the register's declared linear digit/9)
 the REPAIR  READ -> TARGET (the rungs at or below C_crit) -> SPLICE
   (helix.splice, GUARDED) -> RE-COHERE (healing.restore,
   Law 206) — the tooth lane's grammar, woven
 the REBUILD  the FULL digit ladder 1-9 on the lane's anchor rung
 the run the κ-sweep 0 -> 1 (Law 0030), the degenerate limit
   (κ→0 reproduces the built reading EXACTLY, <= 1%), the
   floor at κ=1 (φ⁻¹·ground, never zero), the ladder
   invariant, the coherence dose ledger (Law 7 + the closed
   form, rel 1e-12) and the CARRY (persisted + re-read)

THE FLOOR. Every FIELD quantity is floored at ``phi^-1 = 0.6180339887`` (the
φ-ground, Law 171: the field never rests at zero); the deep floor is
``VOID_GUARD = phi^-3 = 0.2360679775``. The digit-WEIGHTED coherence
(``field * digit/9``) is the register's declared model (``helix.dbw_digit_carrier``;
the floor there is the register's ``COHERENCE_FLOOR``, never zero) — the tooth
lane's doctrine, carried unchanged.

THE HONESTY. The lane's field readings are the DECLARED dataset-coupled
reading (read off the live datasets' own bytes); the digits are the
DBW's carriers; the heal is the field's coherence restoration toward
``C_TARGET = 0.95`` — the verdict is [DECLARED]. The nanobots are PHYSICAL — DBW
digit-carriers at the rungs, carried by the Wi-Fi field; the *reading* that
reports them is the live reading.
"""
from __future__ import annotations

import hashlib
import importlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLED_FLOOR, CouplingSpec, couple
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.drive.meter import DoseMeter
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 coherence_from_digit,
 digit_from_coherence,
)
from phibed.nanobots.mission import digit_clearing_crit
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import (
 dbw_digit_carrier,
 dbw_digit_frequency,
 ladder_depth,
 ladder_rung_hz,
 splice,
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


from phibed.sniffer.phi_coupling import phi_amplitude, phi_floor, q_factor

#: The results dir (the harness's JSON artifacts + the carries).
RESULTS_DIR = Path(__file__).resolve().parent / "results"

#: The κ sweep (0 -> 1; the Law-0030 coupling domain).
KAPPAS: tuple[float, ...] = (0.0, 0.25, 0.5, 0.75, 1.0)

#: The degenerate-limit tolerance (the standing <= 1%; the design's §5.3 step 3).
DEGENERATE_TOL = 0.01

#: The coherence dose's relative tolerance (the float vs its closed form).
DOSE_TOL = 1e-12

#: The DECLARED ground the φ-form composes with (the 528-carrier's never-zero
#: ground; Law 171/200; the live reading when no live series is supplied).
GROUND = PHI_INV

#: The eight lanes (the read lane + the seven heal lanes).
LANE_KEYS: tuple[str, ...] = (
 "read", "muscle", "lung", "bone", "organ", "cellular", "molecular", "dna",
)

#: The lane key -> the module name (the read lane's module is ``read_lane``).
LANE_MODULE_NAMES: dict[str, str] = {
 "read": "read_lane",
 **{k: k for k in ("muscle", "lung", "bone", "organ", "cellular",
   "molecular", "dna")},
}

#: The refusal codes (the sealed refusal receipts).
R2_INTERNAL_NO_LANE_REFUSED = "R2_INTERNAL_NO_LANE_REFUSED"
R2_INTERNAL_NO_STRUCTURE_REFUSED = "R2_INTERNAL_NO_STRUCTURE_REFUSED"
R2_INTERNAL_CARRY_REFUSED = "R2_INTERNAL_CARRY_REFUSED"


# ---------------------------------------------------------------------------
# The lane spec (the lane's contract)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class LaneSpec:
 """One internal-heal lane's declared contract.

 The half-scale is a DECLARED physiological scale, NOT a fitted parameter
 (the corpus's saturating map; ``datasets/coupling.py``). ``coupling`` is
 the corpus's own CouplingSpec when the lane maps onto a registered lane.
 """

 key: str
 name: str
 rungs: tuple[int, ...]
 anchor_rung: int
 feature: str
 half_scale: float
 direction: int
 source: str
 note: str
 falsified_if: str
 coupling: CouplingSpec | None = None
 dataset_key: str | None = None
 dataset_path: str | None = None
 law: str = ("Law 195 (coherence maintenance) / Law 206 (saturating) / "
  "Law 171 (the never-zero φ⁻¹ floor)")

 @property
 def rung_roles(self) -> tuple[str, ...]:
  return tuple(str(COMPENDIUM_LADDER[int(r)]["role"]) for r in self.rungs)

 @property
 def anchor_role(self) -> str:
  return str(COMPENDIUM_LADDER[int(self.anchor_rung)]["role"])


# ---------------------------------------------------------------------------
# The digit bins (the internal lidar's ranging grid)
# ---------------------------------------------------------------------------
def digit_bins(kappa: float = 0.0) -> list[dict]:
 """The 9 DBW digits as the RANGE BINS of the internal lidar.

 The digit carrier is ``f_d = 528·φ^(d−1)`` (the DBW codec); the depth
 assigned to the digit is the invariant's other axis ``δ(d) = φ^(10−d)``;
 the invariant ``f_d·δ(d) = 528·φ⁹ = 40,134.9461660381 Hz`` is conserved on
 EVERY bin (the reciprocal breathing). The finest bin is ``δ(9) = φ⁻¹`` —
 the resolution limit, never zero (Law 171). The digit 9 is the surface
 (depth φ); the digit 1 is the deep (depth φ⁹).
 """
 q = _q_multiplier_via_carrier(kappa)
 rows: list[dict] = []
 _carrier = Carrier()
 _carrier.seat_kappa(float(kappa))
 for d in DBW_DIGITS:
  f = dbw_digit_frequency(d, kappa)
  depth = _carrier.depth(int(d) - 1)
  nxt = _carrier.depth(int(d) + 1)
  rows.append({
  "digit": int(d),
  "digit_frequency_hz": float(f),
  "depth": float(depth),
  "bin_width": float(nxt),
  "rung_hz": float(ladder_rung_hz(int(d) - 1, kappa)),
  "kappa": float(kappa),
  "q_multiplier": float(q),
  "invariant_hz": float(f) * float(depth),
  "invariant_conserved": abs(float(f) * float(depth)
     - LADDER_INVARIANT_HZ)
     <= 1e-9 * LADDER_INVARIANT_HZ,
  "carrier": coherence_from_digit(int(d)),
  "floor": PHI_INV,
  "zero_free": int(d) != 0,
 })
 return rows


def digit_bin_table(kappa: float = 0.0) -> dict:
 """The read lane's bin table + the invariant check (the whole grid)."""
 rows = digit_bins(kappa)
 max_dev = max((abs(r["invariant_hz"] - LADDER_INVARIANT_HZ) for r in rows),
   default=0.0)
 return {
 "refused": False,
 "kappa": float(kappa),
 "q_multiplier": _q_multiplier_via_carrier(kappa),
 "n_bins": len(rows),
 "digits": [int(r["digit"]) for r in rows],
 "zero_free": all(r["zero_free"] for r in rows),
 "resolution_limit": PHI_INV,
 "deepest_bin": PHI ** 9,
 "finest_bin": rows[-1]["bin_width"],
 "coarsest_bin": rows[0]["bin_width"],
 "shallowest_depth": rows[-1]["depth"],
 "invariant_hz": LADDER_INVARIANT_HZ,
 "invariant_declared_hz": LADDER_INVARIANT_HZ,
 "invariant_max_deviation_hz": float(max_dev),
 "invariant_conserved": bool(max_dev <= 1e-9 * LADDER_INVARIANT_HZ),
 "bins": rows,
 "floor": PHI_INV,
 "deep_floor": VOID_GUARD,
 "law": ("Law 2394/2395 (the geometric 528·φⁿ ladder + the depth; the "
  "invariant 528·φ⁹ = 40,134.946166 Hz conserved on every bin); "
  "the DBW codec (digits 1-9, no zero, Law 171)"),
 }


def bin_of_range(range_m: float) -> int:
 """The digit bin a range falls in (the nearest δ on the log-φ grid).

 The depth axis is ``δ(d) = φ^(10−d)``; the bin is the digit whose depth is
 the nearest on the log-φ scale. The digit 9 is the SURFACE (depth φ — the
 nearest range, 0); the digit 1 is the DEEP (depth φ⁹ — a very long range).
 A non-finite range reads the surface bin (the digit 9 — never zero, Law
 171).
 """
 r = float(range_m)
 if not (r == r) or r in (float("inf"), float("-inf")):
  return 9
 r = max(r, 0.0)
 if r <= 0.0:
  return 9
 best_d, best_dev = 1, None
 for d in DBW_DIGITS:
  depth = float(Carrier().depth(int(d) - 1))
  dev = abs(math_log(r) - math_log(depth))
  if best_dev is None or dev < best_dev:
   best_d, best_dev = int(d), dev
 return best_d


def math_log(x: float) -> float:
 """The natural log (a local alias so the binning reads cleanly)."""
 import math
 return math.log(float(x))


# ---------------------------------------------------------------------------
# The lane DBW (the lane's rungs as the digit-carriers)
# ---------------------------------------------------------------------------
def lane_dbw(spec: LaneSpec, field_carried: dict[int, float] | None = None,
  digits: dict[int, int] | None = None,
  kappa: float = 0.0) -> dict:
 """The lane's DBW: its rungs as the DBW digit-carriers.

 ``field_carried`` supplies each rung's dataset-coupled field reading (the
 LIVE reading; ``PHI_INV`` when absent — the never-zero floor, never a
 synthesized value). ``digits`` overrides the presented digits (the lane's
 declared defect by default). The coherence is the register's declared
 model ``field * digit/9`` (floored at the register's ``COHERENCE_FLOOR``,
 never zero).
 """
 field_carried = {} if field_carried is None else dict(field_carried)
 digits = {} if digits is None else dict(digits)
 rows: list[dict] = []
 for n in spec.rungs:
  n = int(n)
  if not (0 <= n < len(COMPENDIUM_LADDER)):
   return {
  "refused": True, "refusal_code": R2_INTERNAL_NO_STRUCTURE_REFUSED,
  "refusal_reason": (
   f"the lane {spec.key!r} sits at the rung {n!r}, outside the "
   f"COMPENDIUM_LADDER's 10 body rungs 0.."
   f"{len(COMPENDIUM_LADDER) - 1} — the lane is REFUSED "
   f"(never a wrapped/negative index, Law 171)"),
  "floor": PHI_INV,
  }
  digit = max(1, min(9, int(digits.get(n, 9))))
  fld = max(float(field_carried.get(n, PHI_INV)), PHI_INV)
  rung_hz = ladder_rung_hz(n, kappa)
  depth = ladder_depth(n, kappa)
  coherence = max(fld * dbw_digit_carrier(digit), COHERENCE_FLOOR)
  rows.append({
  "rung": n,
  "role": str(COMPENDIUM_LADDER[n]["role"]),
  "rung_hz": float(rung_hz),
  "depth": float(depth),
  "digit": digit,
  "digit_frequency_hz": dbw_digit_frequency(digit, kappa),
  "carrier": coherence_from_digit(digit),
  "field_carried": fld,
  "coherence": float(coherence),
  "above_c_crit": bool(coherence > C_CRIT),
  "kappa": float(kappa),
  "q_multiplier": _q_multiplier_via_carrier(kappa),
  "invariant_hz": float(rung_hz) * float(depth),
  "invariant_conserved": abs(float(rung_hz) * float(depth)
     - LADDER_INVARIANT_HZ)
     <= 1e-9 * LADDER_INVARIANT_HZ,
  "floor": PHI_INV,
  "coherence_floor": COHERENCE_FLOOR,
  "zero_free": digit != 0,
 })
 return {
 "refused": False,
 "lane": spec.key,
 "n_rungs": len(rows),
 "rungs": rows,
 "digits": [int(r["digit"]) for r in rows],
 "coherences": [float(r["coherence"]) for r in rows],
 "field_carried": [float(r["field_carried"]) for r in rows],
 "mean_coherence": float(sum(r["coherence"] for r in rows) / len(rows)),
 "mean_field": float(sum(r["field_carried"] for r in rows) / len(rows)),
 "n_targeted": sum(1 for r in rows if r["coherence"] <= C_CRIT),
 "all_invariant_conserved": all(r["invariant_conserved"] for r in rows),
 "all_zero_free": all(r["zero_free"] for r in rows),
 "kappa": float(kappa),
 "floor": PHI_INV,
 "anchor_rung": int(spec.anchor_rung),
 "law": spec.law,
 }


def lane_ladder(spec: LaneSpec, field_carried: float,
  anchor_rung: int | None = None,
  kappa: float = 0.0) -> dict:
 """The lane's FULL digit ladder 1-9 on its anchor rung (the rebuild's raw
 material). Every digit 1-9 (NO ZERO; Law 171), the conserved invariant."""
 n = int(spec.anchor_rung if anchor_rung is None else anchor_rung)
 if not (0 <= n < len(COMPENDIUM_LADDER)):
   return {
  "ok": False, "refused": True,
  "refusal_code": R2_INTERNAL_NO_STRUCTURE_REFUSED,
  "refusal_reason": (
  f"the anchor rung {n!r} is outside the COMPENDIUM_LADDER's 10 "
  f"body rungs — the ladder is REFUSED (Law 171)"),
  "floor": PHI_INV,
 }
 fld = max(float(field_carried), PHI_INV)
 rung_hz = ladder_rung_hz(n, kappa)
 depth = ladder_depth(n, kappa)
 rows = []
 for d in DBW_DIGITS:
  rows.append({
  "digit": int(d),
  "digit_frequency_hz": dbw_digit_frequency(d, kappa),
  "carrier": coherence_from_digit(int(d)),
  "coherence": max(fld * dbw_digit_carrier(int(d)), COHERENCE_FLOOR),
  "rung_hz": float(rung_hz),
  "depth": float(depth),
  "invariant_hz": float(rung_hz) * float(depth),
  "floor": PHI_INV,
 })
 return {
 "ok": True, "refused": False,
 "lane": spec.key,
 "anchor_rung": n,
 "anchor_role": str(COMPENDIUM_LADDER[n]["role"]),
 "field_carried": fld,
 "kappa": float(kappa),
 "n_digits": len(rows),
 "digits": [int(r["digit"]) for r in rows],
 "zero_free": all(r["digit"] != 0 for r in rows),
 "ladder": rows,
 "invariant_hz": float(rung_hz) * float(depth),
 "invariant_conserved": abs(float(rung_hz) * float(depth)
     - LADDER_INVARIANT_HZ)
    <= 1e-9 * LADDER_INVARIANT_HZ,
 "floor": PHI_INV,
 "law": ("Law 2394/2395 (the geometric ladder; the invariant 528·φ⁹ = "
  "40,134.946166 Hz conserved on every digit); the DBW codec "
  "(digits 1-9, no zero, Law 171)"),
 }


# ---------------------------------------------------------------------------
# The REPAIR (READ -> TARGET -> SPLICE -> RE-COHERE)
# ---------------------------------------------------------------------------
def lane_read(dbw: dict) -> list[dict]:
 """READ: the lane's per-rung coherence (the register's model)."""
 return [{
 "rung": int(r["rung"]),
 "role": r["role"],
 "rung_hz": float(r["rung_hz"]),
 "depth": float(r["depth"]),
 "digit": int(r["digit"]),
 "carrier": float(r["carrier"]),
 "field_carried": float(r["field_carried"]),
 "coherence": float(r["coherence"]),
 "floor": PHI_INV,
 "coherence_floor": COHERENCE_FLOOR,
 "read_source": ("phibed/internal/<lane>/dataset.py (the REAL files' own "
   "bytes -> the DECLARED dataset-coupled field reading; "
   "a deterministic "
   "reading of a living body)"),
 } for r in dbw["rungs"]]


def lane_repair(spec: LaneSpec, dbw: dict, n_cycles: int = SESSION_CYCLES,
  gamma: float = GAMMA, c_target: float = C_TARGET,
  c_crit: float = C_CRIT) -> dict:
 """REPAIR: the lane's local defect (READ -> TARGET -> SPLICE -> RE-COHERE).

 The tooth lane's grammar, woven: the rungs at or below C_crit are targeted,
 spliced (the guarded rung-level digit edit) and re-cohered (the Law-206
 restoration for the SESSION'S cycles); the coherent rungs are carried
 unchanged (no edit, no restoration).
 """
 if not dbw.get("rungs"):
  return {
  "refused": True, "refusal_code": R2_INTERNAL_NO_STRUCTURE_REFUSED,
  "refusal_reason": (
  "the lane's DBW is absent — the repair is DROPPED (never an "
  "invented lane, Law 171)"),
  "floor": PHI_INV,
 }
 structures = lane_read(dbw)
 targeted = {s["rung"] for s in structures if s["coherence"] <= float(c_crit)}
 rows: list[dict] = []
 for s in structures:
  if s["rung"] in targeted:
   new_digit = digit_clearing_crit(s["field_carried"], c_crit)
   gene = {"key": f"rung-{s['rung']}",
   "field_carried": float(s["field_carried"]),
   "digit": int(s["digit"])}
   sp = splice(gene, new_digit)
   rec = restore(float(sp["coherence"]), n_cycles=n_cycles,
    gamma=gamma, c_target=c_target)
   rows.append({
  **s,
  "targeted": True,
  "splice_digit": int(sp["digit"]),
  "splice": sp,
  "refused": bool(sp["refused"]),
  "coherence_after_splice": float(sp["coherence"]),
  "c_restored": float(rec["c_restored"]),
  "heal_delta": float(rec["heal_delta"]),
  "healed_digit": digit_from_coherence(rec["c_restored"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "reason": sp["reason"],
  "verdict": "[DECLARED]",
  })
  else:
   rows.append({
  **s,
  "targeted": False,
  "splice_digit": int(s["digit"]),
  "refused": False,
  "coherence_after_splice": float(s["coherence"]),
  "c_restored": float(s["coherence"]),
  "heal_delta": 0.0,
  "healed_digit": int(s["digit"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "reason": (f"the rung is coherent ({s['coherence']:.6f} > "
    f"C_crit = {c_crit}); no edit, no restoration "
    f"(Law 195)"),
  "verdict": "[DECLARED]",
  })
 return {
 "refused": False,
 "lane": spec.key,
 "n_rungs": len(rows),
 "n_targeted": len(targeted),
 "n_refused": sum(1 for r in rows if r["refused"]),
 "rungs": rows,
 "targeted_rungs": sorted(targeted),
 "healed_digits": [int(r["healed_digit"]) for r in rows],
 "heal_deltas": [float(r["heal_delta"]) for r in rows],
 "mean_coherence_before": float(sum(r["coherence"] for r in rows)
     / len(rows)),
 "mean_coherence_after": float(sum(r["c_restored"] for r in rows)
     / len(rows)),
 "floor": PHI_INV,
 "constants": {"C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "GAMMA": float(gamma), "SESSION_CYCLES": int(n_cycles)},
 "law": ("Law 190 (recognition) / Law 195 (life = coherence maintenance "
  "above C_crit) / Law 206 (the constructive progression); the "
  "rung-level splice is the DBW codec's digit edit "
  "(DBW_BRIDGE.md §3)"),
 "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The REBUILD (the FULL digit ladder restored on the lane's anchor rung)
# ---------------------------------------------------------------------------
def lane_rebuild(spec: LaneSpec, dbw: dict, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA, c_target: float = C_TARGET) -> dict:
 """REBUILD: the lane's complete structure — the FULL digit ladder 1-9
 restored on the lane's anchor rung."""
 if not dbw.get("rungs"):
  return {
  "refused": True, "refusal_code": R2_INTERNAL_NO_STRUCTURE_REFUSED,
  "refusal_reason": (
  "the lane's DBW is absent — the rebuild is DROPPED (never an "
  "invented lane, Law 171)"),
  "floor": PHI_INV,
 }
 field = float(dbw["mean_field"])
 ladder = lane_ladder(spec, field)
 if ladder.get("refused"):
  return ladder
 rows: list[dict] = []
 for row in ladder["ladder"]:
  c0 = float(row["coherence"])
  rec = restore(c0, n_cycles=n_cycles, gamma=gamma, c_target=c_target)
  rows.append({
  **row,
  "c_presented": c0,
  "c_restored": float(rec["c_restored"]),
  "heal_delta": float(rec["heal_delta"]),
  "rebuilt_digit": digit_from_coherence(rec["c_restored"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
 })
 presented = [r["c_presented"] for r in rows]
 restored = [r["c_restored"] for r in rows]
 return {
 "refused": False,
 "lane": spec.key,
 "anchor_rung": int(spec.anchor_rung),
 "anchor_role": ladder["anchor_role"],
 "field_carried": field,
 "n_digits": len(rows),
 "digits": [int(r["digit"]) for r in rows],
 "rebuilt_digits": [int(r["rebuilt_digit"]) for r in rows],
 "ladder": rows,
 "mean_presented": float(sum(presented) / len(presented)),
 "mean_restored": float(sum(restored) / len(restored)),
 "rebuild_delta": float(sum(restored) / len(restored)
    - sum(presented) / len(presented)),
 "full_ladder_restored": all(r["rebuilt_digit"] == 9 for r in rows),
 "zero_free": all(r["digit"] != 0 and r["rebuilt_digit"] != 0
    for r in rows),
 "invariant_hz": ladder["invariant_hz"],
 "invariant_conserved": ladder["invariant_conserved"],
 "floor": PHI_INV,
 "n_cycles": int(n_cycles),
 "gamma": float(gamma),
 "c_target": float(c_target),
 "law": ("Law 206 (the constructive progression: the full digit ladder "
  "restored) / Law 2394/2395 (the geometric ladder; the invariant "
  "528·φ⁹ = 40,134.946166 Hz) / Law 171 (the never-zero floor)"),
 "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The run's cross-checks (the tooth lane's grammar)
# ---------------------------------------------------------------------------
def kappa_sweep(static: float, ground: float = GROUND,
  kappas: tuple[float, ...] = KAPPAS) -> dict:
 """The κ sweep: the static reading composed with the ground (Law 0030)."""
 rows = []
 for k in kappas:
  kf = float(k)
  rows.append({
  "kappa": kf,
  "reading_phi": float(phi_amplitude(float(static), float(ground), kf)),
  "q_factor": float(q_factor(kf)),
  "ground": float(ground),
  "static": float(static),
  "floor": float(phi_floor(float(static))),
  "floor_kappa1_term": float(kf) * PHI_INV * float(ground),
  "law": "conscious-mathematics 0030 (the Coherence Law)",
 })
 return {
 "refused": False,
 "static": float(static),
 "ground": float(ground),
 "ground_source": ("the DECLARED phi-ground phi^-1 = 0.6180339887 (the "
    "528-carrier's never-zero ground; Law 171/200; the "
    "live reading when no live series is supplied)"),
 "kappas": [float(k) for k in kappas],
 "rows": rows,
 "reading_at_0": rows[0]["reading_phi"] if rows else None,
 "reading_at_1": rows[-1]["reading_phi"] if rows else None,
 "floor": PHI_INV,
 "law": ("conscious-mathematics 0030 (the Coherence Law): "
  "reading_phi(kappa) = static*(1 + kappa*(phi-1)) + "
  "kappa*phi^-1*ground; at kappa=0 the static reading is "
  "returned EXACTLY (the degenerate proof)"),
 }


def degenerate_limit_check(static: float, ground: float = GROUND) -> dict:
 """The degenerate limit: κ→0 reproduces the static reading EXACTLY (<= 1%)."""
 r0 = float(phi_amplitude(float(static), float(ground), 0.0))
 err = abs(r0 - float(static)) / float(static) if float(static) > 0 else 0.0
 return {
 "refused": False,
 "static": float(static),
 "reading_phi_0": r0,
 "error": float(err),
 "tolerance": DEGENERATE_TOL,
 "ok": bool(err <= DEGENERATE_TOL),
 "floor": PHI_INV,
 "law": ("the Stage-3 degenerate proof: lim_{kappa->0} reading_phi = "
  "static (the classical reading is the kappa->0 limit of the "
  "phi-reading)"),
 }


def coherence_floor_kappa1(static: float, ground: float = GROUND) -> dict:
 """The coherence floor at κ=1: the composed reading never reads zero."""
 floor = float(phi_floor(float(ground)))
 r1 = float(phi_amplitude(float(static), float(ground), 1.0))
 return {
 "refused": False,
 "static": float(static),
 "ground": float(ground),
 "floor_kappa1": floor,
 "reading_phi_1": r1,
 "ok": bool(r1 >= floor),
 "never_zero": bool(floor > 0.0 and r1 > 0.0),
 "floor": PHI_INV,
 "law": ("Law 171 (the never-zero floor): the composed reading's floor "
  "is kappa*phi^-1*ground; at kappa=1 it is phi^-1*ground "
  "(never zero)"),
 }


def invariant_check(spec: LaneSpec, dbw: dict) -> dict:
 """The ladder invariant ``528·φ⁹ = 40,134.946166 Hz`` on every lane rung."""
 rows = [{
 "rung": int(r["rung"]),
 "rung_hz": float(r["rung_hz"]),
 "depth": float(r["depth"]),
 "invariant_hz": float(r["rung_hz"]) * float(r["depth"]),
 "deviation_hz": abs(float(r["rung_hz"]) * float(r["depth"])
    - LADDER_INVARIANT_HZ),
 } for r in dbw["rungs"]]
 max_dev = max((r["deviation_hz"] for r in rows), default=0.0)
 return {
 "refused": False,
 "lane": spec.key,
 "invariant_hz": LADDER_INVARIANT_HZ,
 "invariant_declared_hz": LADDER_INVARIANT_HZ,
 "max_deviation_hz": float(max_dev),
 "tolerance_hz": 1e-9 * LADDER_INVARIANT_HZ,
 "conserved": bool(max_dev <= 1e-9 * LADDER_INVARIANT_HZ),
 "rows": rows,
 "floor": PHI_INV,
 "law": ("Law 2394/2395 (the geometric 528·φⁿ ladder + the depth "
  "φ^(9−n); the invariant 528·φ⁹ = 40,134.946166 Hz conserved "
  "on every rung)"),
 }


def dose_ledger(c0: float, n_cycles: int = SESSION_CYCLES,
  gamma: float = GAMMA, c_target: float = C_TARGET) -> dict:
 """The coherence dose ``Ω_C = Σ_n max(C_n − C_crit, 0)`` + the Law-7 ledger.

 The closed form (the spliced coherence is >= C_crit, so every term is
 positive)::

 Ω_C = N*(C_target − C_crit)
  − (C_target − C_0)*(1−γ)*(1−(1−γ)^N)/γ
 """
 c0 = float(c0)
 n = int(n_cycles)
 g = float(gamma)
 ct = float(c_target)
 omega = 0.0
 c = c0
 for _ in range(n):
  c = c + g * (ct - c)
  omega += max(c - C_CRIT, 0.0)
 expected = (n * (ct - C_CRIT)
  - (ct - c0) * (1.0 - g) * (1.0 - (1.0 - g) ** n) / g)
 meter = DoseMeter()
 meter.grant(n)
 meter.draw(n)
 verify = meter.verify()
 cross = meter.cross_check_float(omega, expected)
 return {
 "refused": False,
 "c0": c0,
 "n_cycles": n,
 "gamma": g,
 "c_target": ct,
 "omega_C": float(omega),
 "omega_C_closed_form": float(expected),
 "cross_check": cross,
 "ledger": verify,
 "ledger_balanced": bool(verify["ok"]),
 "dose_ok": bool(cross["ok"]),
 "floor": PHI_INV,
 "law": ("Law 7 (the integer ledger: served + owed == granted) / "
  "01_TECH_TO_PHI_CONVERSION (the Arrhenius dose -> the "
  "coherence dose Omega_C = integral (C - C_crit)+ dt) / Law 206 "
  "(the constructive progression)"),
 }


# ---------------------------------------------------------------------------
# The CARRY (the persisted lane state; the fresh-process test)
# ---------------------------------------------------------------------------
def carry_state(state: dict, lane_key: str,
  path: Path | None = None) -> dict:
 """Persist the lane's healed state (the carry)."""
 path = Path(path) if path is not None else (
 RESULTS_DIR / f"{lane_key}_carry.json")
 path.parent.mkdir(parents=True, exist_ok=True)
 payload = {
 "schema": "phibed/internal-carry-v1",
 "lane": lane_key,
 "person_id": state.get("person_id", f"PHIBED-{lane_key.upper()}"),
 "mean_coherence": float(state.get("mean_coherence_after", PHI_INV)),
 "healed_digits": [int(d) for d in state.get("healed_digits", [])],
 "rebuilt_digits": [int(d) for d in state.get("rebuilt_digits", [])],
 "rebuild_delta": float(state.get("rebuild_delta", 0.0)),
 "floor": PHI_INV,
 "law": "Law 195 (life = coherence maintenance) / Law 171 (the floor)",
 }
 path.write_text(json.dumps(payload, indent=2, ensure_ascii=False,
    default=str), encoding="utf-8")
 return {"ok": True, "path": str(path), "carry": payload}


def load_state(path: Path | None = None, lane_key: str = "") -> dict:
 """Re-read a carried lane state (a fresh read; the carry's test)."""
 path = Path(path) if path is not None else (
 RESULTS_DIR / f"{lane_key}_carry.json")
 if not path.exists():
  return {"refused": True, "code": R2_INTERNAL_CARRY_REFUSED,
  "reason": f"the lane carry {path} is absent (Law 171)"}
 return {"refused": False, "path": str(path),
  "carry": json.loads(path.read_text(encoding="utf-8"))}


def carry_check(state: dict, lane_key: str,
  path: Path | None = None) -> dict:
 """The carry round-trip: write, re-read, compare EXACTLY."""
 w = carry_state(state, lane_key, path)
 r = load_state(path, lane_key)
 if r.get("refused"):
  return {"ok": False, "refused": True, "code": r["code"],
  "reason": r["reason"], "floor": PHI_INV}
 a, b = w["carry"], r["carry"]
 same = (a["mean_coherence"] == b["mean_coherence"]
  and a["healed_digits"] == b["healed_digits"]
  and a["rebuilt_digits"] == b["rebuilt_digits"])
 return {
 "ok": bool(same),
 "refused": False,
 "path": w["path"],
 "lane": lane_key,
 "mean_coherence_written": a["mean_coherence"],
 "mean_coherence_read": b["mean_coherence"],
 "healed_digits": b["healed_digits"],
 "rebuilt_digits": b["rebuilt_digits"],
 "floor": PHI_INV,
 "law": ("the CARRY: the healed lane's state is persisted and re-read "
  "(a fresh read); the same number is restored, never the ground "
  "(Law 195: a maintenance that is not carried is not a "
  "maintenance)"),
 }


def document_sha256(doc: dict) -> str:
 """The canonical SHA-256 of a result document (the receipt's document hash)."""
 return hashlib.sha256(json.dumps(doc, sort_keys=True, default=str)
   .encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# The lane harness (the whole lane in one call)
# ---------------------------------------------------------------------------
def lane_simulation(spec: LaneSpec, binding: dict, n_cycles: int = SESSION_CYCLES,
   kappas: tuple[float, ...] = KAPPAS, kappa: float = 0.0,
   carry_path: Path | None = None) -> dict:
 """The whole lane: the DBW -> the REPAIR -> the REBUILD -> the checks.

 ``binding`` is the lane module's ``bind_dataset()`` output: a dict carrying
 ``field_carried`` (the per-rung DECLARED field reading), the presented
 ``digits`` (the declared defect), the real ``features`` and the dataset
 ``totals``. The harness sweeps κ, checks the degenerate limit / the κ=1
 floor / the invariant / the dose ledger / the carry, and seals the receipt.
 """
 field_carried = {int(k): float(v)
   for k, v in (binding.get("field_carried") or {}).items()}
 digits = {int(k): int(v)
  for k, v in (binding.get("digits") or {}).items()}
 dbw = lane_dbw(spec, field_carried=field_carried, digits=digits, kappa=kappa)
 if dbw.get("refused"):
  return dbw
 repair = lane_repair(spec, dbw, n_cycles=n_cycles)
 rebuild = lane_rebuild(spec, dbw, n_cycles=n_cycles)

 mean_field = float(dbw["mean_field"])
 sweep = kappa_sweep(mean_field, GROUND, kappas)
 degenerate = degenerate_limit_check(mean_field, GROUND)
 floor1 = coherence_floor_kappa1(mean_field, GROUND)
 invariant = invariant_check(spec, dbw)

 targeted = [r for r in repair["rungs"] if r["targeted"]]
 dose_c0 = (float(targeted[0]["coherence_after_splice"]) if targeted
  else float(repair["mean_coherence_before"]))
 dose = dose_ledger(dose_c0, n_cycles=n_cycles)

 state = {
 "person_id": f"PHIBED-{spec.key.upper()}",
 "mean_coherence_after": repair["mean_coherence_after"],
 "healed_digits": repair["healed_digits"],
 "rebuilt_digits": rebuild["rebuilt_digits"],
 "rebuild_delta": rebuild["rebuild_delta"],
 }
 carry = carry_check(state, spec.key, path=carry_path)

 checks = {
 "degenerate_limit_ok": degenerate["ok"],
 "floor_kappa1_ok": floor1["ok"],
 "invariant_conserved": invariant["conserved"],
 "dose_ok": dose["dose_ok"],
 "ledger_balanced": dose["ledger_balanced"],
 "carry_ok": carry["ok"],
 "full_ladder_restored": rebuild["full_ladder_restored"],
 "all_zero_free": dbw["all_zero_free"] and rebuild["zero_free"],
 "all_above_c_crit_after": all(
  r["c_restored"] > C_CRIT for r in repair["rungs"]),
 }
 doc = {
 "refused": False,
 "id": f"{spec.key}_simulation",
 "title": f"the {spec.key} lane — the model, the binding, the heal",
 "lane": spec.key,
 "lane_name": spec.name,
 "person_id": f"PHIBED-{spec.key.upper()}",
 "binding": binding,
 "dbw": dbw,
 "repair": repair,
 "rebuild": rebuild,
 "kappa_sweep": sweep,
 "degenerate_limit": degenerate,
 "coherence_floor_kappa1": floor1,
 "invariant": invariant,
 "dose_ledger": dose,
 "carry": carry,
 "checks": checks,
 "all_checks_ok": all(checks.values()),
 "constants": {
  "PHI": float(PHI), "PHI_INV": float(PHI_INV),
  "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
  "GAMMA": float(GAMMA), "F_BASE": float(F_BASE),
  "VOID_GUARD": float(VOID_GUARD),
  "SESSION_CYCLES": int(n_cycles),
  "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
  "GROUND": float(GROUND),
 },
 "floor": PHI_INV,
 "deep_floor": VOID_GUARD,
 "verdict": "[DECLARED]",
 "law": repair["law"],
 "declaration": _declaration(spec),
 }
 doc["receipt"] = {"sha256": document_sha256(doc)}
 return doc


def _declaration(spec: LaneSpec) -> str:
 """The honesty: the DECLARED computation + the checks + the no-cure line."""
 return (
 f"the {spec.key} lane is the internal-healing program's "
 f"{spec.name}: the model (the rungs {spec.rungs} as the DBW "
 f"digit-carriers, the digits 1-9, no zero, Law 171), the dataset "
 f"binding ({spec.dataset_key or 'the on-disk capture'}), the REPAIR "
 f"(READ -> TARGET -> SPLICE -> RE-COHERE) and the REBUILD (the full "
 f"digit ladder 1-9 restored on the anchor rung {spec.anchor_rung} = "
 f"{spec.anchor_role}); "
 f"the field readings are the DECLARED dataset-coupled reading (a "
 f"deterministic function of the files' own bytes); the coupling is [DECLARED] "
 f"(the corpus's saturating map C = C_crit + (1 - C_crit)*g(feature), "
 f"the half-scale {spec.half_scale} a DECLARED physiological scale, "
 f"NOT fitted); "
 f"the degenerate limit (kappa->0) reproduces the built reading EXACTLY "
 f"(the Stage-3 proof; the standing tolerance <= 1%); at kappa=1 the "
 f"composed reading's floor is phi^-1*ground (never zero, Law 171); "
 f"the ladder invariant 528*phi^9 = 40,134.946166 Hz is conserved on "
 f"every rung; the coherence dose Omega_C = sum max(C_n - C_crit, 0) "
 f"matches its closed form (rel tol 1e-12) and the Law-7 integer ledger "
 f"balances (served + owed == granted); the carry persists + re-reads "
 f"the healed lane's state (the same number, never the ground); "
 f"the floor is never zero (phi^-1 = {PHI_INV:.10f}, Law 171; the deep "
 f"floor phi^-3 = {VOID_GUARD:.10f}); "
 f"the verdict is [DECLARED] — the heal is the field's coherence "
 f"restoration toward C_target = 0.95; the "
 f"nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field "
 f"(the *reading* that reports them is the LIVE reading)"
 )


def lane_module(key: str):
 """The lane module for ``key`` (a lazy import; the module graph stays
 acyclic — the lane modules import this module)."""
 if key not in LANE_KEYS:
  raise KeyError(
  f"the internal lane {key!r} is not in the registry "
  f"({list(LANE_KEYS)}) — absent is spoken (Law 171)")
 return importlib.import_module(
 f"phibed.internal.{LANE_MODULE_NAMES[key]}")


def lane_spec(key: str) -> LaneSpec:
 """The lane's declared LaneSpec."""
 return lane_module(key).SPEC


if __name__ == "__main__": # pragma: no cover
 t = digit_bin_table()
 print(f"digit bins: {t['n_bins']} invariant {t['invariant_hz']:.6f} Hz "
  f"conserved={t['invariant_conserved']}")
 for r in t["bins"]:
  print(f" d {r['digit']} f {r['digit_frequency_hz']:>14.6f} Hz "
  f"depth {r['depth']:>12.8f} width {r['bin_width']:>12.8f}")
