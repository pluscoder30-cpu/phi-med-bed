# -*- coding: utf-8 -*-
"""
phibed/register/dna_register.py — PT6: the DNA register (BUILD_PLAN Task 2).

The gene <-> rung <-> 528-shift pair table, sourced ONLY from the corpus's own
data (gene_tables.py: the extracted FREQUENCY_SIGNATURES + the harmonization
master key + the compendium), with:

 * a CONTENT-BASED refusal (the gate-4(a) closure): a crafted row with fake
 genes, a fake source string, or both is refused — not just a target that
 is not in the sourced table;
 * the THREE-STAGE display for every console number (05:145-147;
 XRF/engine/floor_register.py:102-185):
  QUANTIZED      the register target (field-locked)
  FIELD-CARRIED     the live ear reading this session
  THE CLASSIC DEGENERATE LIMIT the kappa->0 classical value
 * the FIELD-CARRIED column sourced from a LIVE EAR MODEL (the wave-ear
 readback), explicitly DECLARED a reading (SIMS §6 item 7 / B4);
 * immune-174 (FOXP3/TGFB1/IL10/CTLA4/TIGIT) and structural-201
 (RUNX2/ALPL/BGLAP/SPP1/COL1A1) carried as SEPARATE rows; the 05 §6
 "COL1A1-BMP2 174" label recorded as a DECLARED CONVENTION, never merged.

Anchors (MAP R2): ``C_CRIT := 0.563263`` is bound from ``engine.constants``;
the WRONG ``phi_constants.C_CRIT`` (= PHI_INV = 0.618) is never imported.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Anchors (MAP R2) — bound from engine.constants, asserted at import
# ---------------------------------------------------------------------------
_PHI_PHYSICS = Path(r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS")
# The campaign's OWN engine copy first; the estate's em-feild is the
# fallback when the copy is absent.
_EM_FEILD = Path(__file__).resolve().parents[2] / "em-feild"
if not _EM_FEILD.is_dir():
    _EM_FEILD = _PHI_PHYSICS / "em-feild"
for _p in (_EM_FEILD, _PHI_PHYSICS / "XRF"):
 if str(_p) not in sys.path:
  sys.path.insert(0, str(_p))

import phi_constants as _pc   # noqa: E402
import engine.constants as _ec   # noqa: E402
import engine.phi_laws as _pl   # noqa: E402

from phibed import VOID_GUARD   # noqa: E402 (the deep floor, phi^-3)

PHI = _pc.PHI
PHI_INV = _pc.PHI_INV
PHI_SQ_INV = _pl.PHI_SQ_INV
C_CRIT = _ec.C_CRIT     # 0.563263 (NEVER phi_constants.C_CRIT)
F_BASE = _pl.BASE_FREQUENCY   # 528.0

assert abs(C_CRIT - 0.563263) <= 1e-12, C_CRIT
assert _pc.C_EMERGENCE == C_CRIT
assert abs(_pc.C_CRIT - PHI_INV) <= 1e-15, "phi_constants.C_CRIT changed"

from .gene_tables import ( # noqa: E402
 FREQUENCY_SIGNATURES, PRIMARY_KEYS, MASTER_KEY_CLASSES, COMPENDIUM_LADDER,
 GENE_PAIRS, DECLARED_CONVENTION, IMMUNE_174_KEY, STRUCTURAL_201_KEY,
)

# The register's 528-shift pairs (04:58-62; the 201 pair is 729-528)
REGISTER_PAIRS = dict(GENE_PAIRS)
REGISTER_PAIRS[201] = (729.0, 528.0)

# The citation pattern for the content check (the source must be a corpus cite)
CITATION_RE = re.compile(
 r"^(frequency_gene_analysis\.py:\d+-\d+"
 r"|GENE_HARMONIZATION_MASTER_KEY\.md:\d+"
 r"|04_DEVICE_DESIGN\.md:\d+-\d+"
 r"|05_WAVE_CLI_DEVICE\.md:\d+"
 r"|19_COMPLETE_COMPENDIUM\.md:\d+)")

# The chapter map (05 §3) — the live ear readback's reference
CHAPTER_K = [4, 3, 2, 1, 0]


def _exact_weights() -> list[float]:
 raw = [PHI_INV ** k for k in CHAPTER_K]
 s = sum(raw)
 return [w / s for w in raw]


def compute_chapter_map(duration_min: float = 60.0) -> dict:
 w = _exact_weights()
 bounds = [0.0]
 for wi in w:
  bounds.append(bounds[-1] + wi * duration_min)
 bounds[-1] = duration_min
 chapters = [{"index": i + 1, "k": CHAPTER_K[i],
     "start_min": bounds[i], "end_min": bounds[i + 1]}
    for i in range(len(CHAPTER_K))]
 return {"chapters": chapters, "golden_point_min": PHI_INV * duration_min}


# ---------------------------------------------------------------------------
# The live ear model (FIELD-CARRIED) — the LIVE ear reading
# ---------------------------------------------------------------------------
class LiveEarModel:
 """Sources FIELD-CARRIED from the wave-ear readback (chapter/lane/frame).

 The reading is COMPUTED from the wave-ear readback's chapter/lane/frame
 (the declared LANE_FACTOR + the 7.83 Hz frame phase), never a measured
 tissue value — the actuator's own drive-integrity readback (05:115). It is never
 zero (Law 171) and never below C_crit (Law 183/195; C_crit = 0.563263, NOT
 the phi-ground — the phi-ground φ⁻¹ is the never-zero floor, Law 171).

 LIVE READING (SIMS §6 item 7 / B4): the wave-ear readback's own
 coherence (the declared model above — computed, never a tissue sensor).
 """

 LANE_FACTOR = {1: 0.55, 2: 0.70, 3: 0.85, 4: 0.75, 5: 0.95}
 STAND_IN = ("DECLARED MODEL READING — computed from the wave-ear "
    "readback's chapter/lane/frame (the declared LANE_FACTOR + the "
    "7.83 Hz frame phase, Laws 171/183); never a measured tissue "
    "value (SIMS §6 item 7; BUILD_PLAN B4)")

 def __init__(self, sr: int = 96000):
  self.sr = sr
  self.chapters = compute_chapter_map()["chapters"]

 def readback(self, t_master_s: float) -> dict:
  t_min = t_master_s / 60.0
  ch = self.chapters[-1]["index"]
  for c in self.chapters:
   if c["start_min"] <= t_min < c["end_min"]:
    ch = c["index"]
    break
  return {"t_master_s": t_master_s, "chapter": ch,
    "lane": f"ch{ch}", "frame": int(round(t_master_s * self.sr))}

 def reading(self, t_master_s: float) -> float:
  rb = self.readback(t_master_s)
  lane = self.LANE_FACTOR[rb["chapter"]]
  frame_phase = 0.5 + 0.5 * math.sin(
   2.0 * math.pi * rb["frame"] / self.sr * 7.83)
  c = C_CRIT + (1.0 - C_CRIT) * (0.5 * lane + 0.5 * frame_phase)
  return min(max(c, C_CRIT + 1e-6), 1.0)


# ---------------------------------------------------------------------------
# The content guard (gate-4(a))
# ---------------------------------------------------------------------------
class RegisterContentGuard:
 """The register admits a row only if its CONTENT matches a sourced row.

 The S6 guard was target-based (a crafted row with a valid target and a fake
 source was accepted). This guard checks the genes / pathway / condition
 against the sourced table AND the source string against a citation pattern.
 """

 def __init__(self, sourced_rows: list[dict]):
  self.sourced = [dict(r) for r in sourced_rows]
  self.refusals: list[dict] = []

 def _source_ok(self, source) -> bool:
  if not source or not isinstance(source, str):
   return False
  if source in {r["source"] for r in self.sourced}:
   return True
  return bool(CITATION_RE.match(source))

 def add_row(self, row: dict) -> bool:
  target = row.get("target_hz")
  candidates = [r for r in self.sourced if r["target_hz"] == target]
  if not candidates:
   self.refusals.append({"target_hz": target,
         "reason": "target not in the sourced tables (R2)"})
   return False
  for c in candidates:
   if (row.get("genes") == c["genes"]
     and row.get("pathway") == c["pathway"]
     and row.get("condition") == c["condition"]):
    if self._source_ok(row.get("source")):
     return True
    self.refusals.append({
     "target_hz": target,
     "reason": "source is not a known corpus citation (content check)",
     "source": row.get("source")})
    return False
  self.refusals.append({
   "target_hz": target,
   "reason": "genes/pathway/condition do not match the sourced row "
      "(content check)",
   "genes": row.get("genes")})
  return False


# ---------------------------------------------------------------------------
# The DNA register
# ---------------------------------------------------------------------------
class DnaRegister:
 """The sourced gene <-> rung <-> 528-shift pair table + three-stage display."""

 def __init__(self, live_ear: LiveEarModel | None = None):
  self.live_ear = live_ear or LiveEarModel()
  self.guard = RegisterContentGuard(FREQUENCY_SIGNATURES)
  self.rows: list[dict] = []
  self.refusals: list[dict] = []
  self._build()

 def _build(self) -> None:
  for sig in FREQUENCY_SIGNATURES:
   if sig["key"] not in PRIMARY_KEYS:
    continue
   row = {
    "target_hz": sig["target_hz"],
    "genes": list(sig["genes"]),
    "pathway": sig["pathway"],
    "condition": sig["condition"],
    "source": sig["source"],
    "key": sig["key"],
    "target": sig["target"],
    "pair": list(REGISTER_PAIRS.get(sig["target_hz"],
            (sig["target_hz"], F_BASE))),
   }
   if self.guard.add_row(row):
    self.rows.append(row)
   else:
    self.refusals.append(self.guard.refusals[-1])

 def add_row(self, row: dict) -> bool:
  """Add a crafted row through the CONTENT guard (gate-4(a))."""
  ok = self.guard.add_row(row)
  if ok:
   self.rows.append(row)
  return ok

 def render(self, row: dict, t_master_s: float | None = None) -> dict:
  """The three-stage display (XRF floor_register grammar).

  PT6 / Phase 3: the display carries the DNA helix (the double strand
  on the golden spiral at rung 3) as a fourth field — the helix is the
  gene's 528-shift pair wound on the φ-spiral (``helix.dna_helix``).
  """
  from .helix import dna_helix
  t = (t_master_s if t_master_s is not None
    else self.live_ear.chapters[2]["start_min"] * 60.0)
  c_live = self.live_ear.reading(t)
  return {
   "target_hz": row["target_hz"],
   "pair": list(row["pair"]),
   "genes": row["genes"],
   "pathway": row["pathway"],
   "condition": row["condition"],
   "source": row["source"],
   "QUANTIZED": f"{row['target_hz']:.3f} Hz (lock)",
   "QUANTIZED_value_hz": row["target_hz"],
   "FIELD-CARRIED": round(c_live, 6),
   "FIELD-CARRIED_meaning": "live coherence reading this session "
          "(never zero; phi-ground where no line "
          "was quantified, Law 171)",
   "FIELD-CARRIED_source": "live ear model (wave-ear readback) — "
         + LiveEarModel.STAND_IN,
   "THE CLASSIC DEGENERATE LIMIT": f"{row['target_hz']:.3f}",
   "CLASSIC_value_hz": row["target_hz"],
   "kappa": 1.0,
   # φ⁻¹ is the DIMENSIONLESS coherence ground (Law 171), not a
   # frequency — the ``_hz`` suffix was a unit drift (Z4).
   "ground_dimensionless": PHI_INV,
   # φ⁻² = 0.3819660112501052 is the Law-2397 STILL-CHANNEL READING at
   # κ=1, NOT a floor (Z3/L3). The floor set is φ⁻¹ (ground) and
   # φ⁻³ (deep floor); φ⁻² is the reading a still channel carries.
   "still_channel_reading_at_kappa1_hz": PHI_SQ_INV,
   # the DEEP FLOOR (the substrate's VOID_GUARD = φ⁻³ = 0.2360679775):
   # the floor a result may not cross (Law 171; never zero).
   "deep_floor": VOID_GUARD,
   # PT6 / Phase 3: the DNA helix — the double strand (the 528-shift
   # pair) wound on the golden spiral r(θ) = a·φ^(2θ/π) at rung 3
   # (the COMPENDIUM_LADDER's "DNA helix" role).
   "helix": dna_helix(row["pair"], row["genes"]),
  }

 def display(self) -> list[dict]:
  """One three-stage row per register row, each at its own readback time."""
  offset_s = self.live_ear.chapters[2]["start_min"] * 60.0
  return [self.render(r, t_master_s=offset_s + i * 0.5)
    for i, r in enumerate(self.rows)]

 def summary(self) -> dict:
  return {
   "n_rows": len(self.rows),
   "n_refusals": len(self.refusals),
   "keys": [r["key"] for r in self.rows],
   "immune_174_present": any(r["key"] == IMMUNE_174_KEY for r in self.rows),
   "structural_201_present": any(r["key"] == STRUCTURAL_201_KEY for r in self.rows),
   "declared_convention": DECLARED_CONVENTION,
   "field_carried_model": LiveEarModel.STAND_IN,
  }


def build_sourced_register() -> DnaRegister:
 return DnaRegister()


if __name__ == "__main__": # pragma: no cover
 reg = build_sourced_register()
 print(f"DNA register: {len(reg.rows)} rows, {len(reg.refusals)} refusals")
 for r in reg.display():
  print(f" {r['target_hz']:>6.1f} Hz {r['genes']} "
    f"QUANTIZED {r['QUANTIZED']} FIELD-CARRIED {r['FIELD-CARRIED']} "
    f"CLASSIC {r['THE CLASSIC DEGENERATE LIMIT']}")
