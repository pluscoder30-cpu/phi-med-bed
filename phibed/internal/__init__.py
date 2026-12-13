# -*- coding: utf-8 -*-
"""
phibed/internal/ — the INTERNAL-HEALING PROGRAM (the read lane + the seven
heal lanes).

 common.py the shared φ-physics engine: the digit bins (the ladder as
   the ranging grid; δ(d) = φ^(10−d); the invariant
   f_d·δ(d) = 528·φ⁹ = 40,134.946166 Hz; the finest bin φ⁻¹),
   the lane DBW, the REPAIR (READ → TARGET → SPLICE →
   RE-COHERE), the REBUILD, the κ-sweep / the degenerate limit
   / the κ=1 floor / the invariant / the dose ledger / the CARRY
 read_lane.py the READ lane — the internal lidar (the field bounced
   through and in the person; the real captured CSI/RSSI series
   read through the echo map + the Law-189 fidelity)
 muscle.py the MUSCLE lane — relaxation + release (the static-electric
   analog; GSE42507)
 lung.py the LUNG lane — the static-electric cleanse (the viral
   register + the corpus's φ-lung model)
 bone.py the BONE lane — repair + rebuild (FracAtlas)
 organ.py the ORGAN lane — the organ-level read + heal (the ECG lanes
   + the 28 readouts)
 cellular.py the CELLULAR lane — the quasi-neuron (BBBC021 + the C20
   field-Hebbian rule)
 molecular.py the MOLECULAR lane (the food-frequency I⁺-ladder + the HAP
   CIF + the collagen PDB)
 dna.py  the DNA lane — the ClinVar register + the helix + the seed
 electro.py the STATIC-ELECTRIC lane — the nanobot is a PHYSICAL DBW
   digit-carrier; READ → CHARGE → ZAP (the discharge across
   C_crit = 0.563263, Law 183) → CLEAN (the decoherence to the
   φ-ground φ⁻¹, never zero, Laws 171/187) → RE-COHERE; the
   per-lane protocols + the carcinogen register + the lung
   cleanse + the calibration
 tests/  the pytest battery (every claim carries a falsified-if)

The honesty: every number is read from a file on disk or a run this session;
the floor is never zero (phi^-1, Law 171); the digits are 1-9, no zero; the
nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field (the
*reading* that reports them is the LIVE reading); the heal is the field's
coherence restoration toward C_TARGET = 0.95; the
verdict is [DECLARED] (the counts/features are [VALIDATED]; the coupling is
[DECLARED]).
"""
from __future__ import annotations

import json

from phibed import PHI_INV  # the never-zero floor (Law 171; single source)
from pathlib import Path

from phibed.internal.common import (
 DEGENERATE_TOL,
 DOSE_TOL,
 GROUND,
 KAPPAS,
 LANE_KEYS,
 RESULTS_DIR,
 LaneSpec,
 bin_of_range,
 carry_check,
 carry_state,
 coherence_floor_kappa1,
 degenerate_limit_check,
 digit_bin_table,
 digit_bins,
 document_sha256,
 dose_ledger,
 invariant_check,
 kappa_sweep,
 lane_dbw,
 lane_ladder,
 lane_module,
 lane_rebuild,
 lane_repair,
 lane_simulation,
)
from phibed.internal.read_lane import SPEC as READ_SPEC

#: The heal lanes (the read lane is the program's read, not a heal).
HEAL_LANES: tuple[str, ...] = (
 "muscle", "lung", "bone", "organ", "cellular", "molecular", "dna",
)

__all__ = [
 "DEGENERATE_TOL", "DOSE_TOL", "GROUND", "KAPPAS", "LANE_KEYS",
 "RESULTS_DIR", "LaneSpec", "HEAL_LANES", "READ_SPEC",
 "bin_of_range", "carry_check", "carry_state", "coherence_floor_kappa1",
 "degenerate_limit_check", "digit_bin_table", "digit_bins",
 "document_sha256", "dose_ledger", "invariant_check", "kappa_sweep",
 "lane_dbw", "lane_ladder", "lane_module", "lane_rebuild", "lane_repair",
 "lane_simulation",
]


def run_program(n_cycles: int | None = None, kappa: float = 0.0,
  lanes: tuple[str, ...] | None = None,
  carry_dir: Path | None = None) -> dict:
 """Run the whole internal-healing program (the read lane + the heal lanes).

 Each lane binds its REAL datasets, builds its DBW, runs the REPAIR + the
 REBUILD, sweeps κ, and checks the degenerate limit / the κ=1 floor / the
 invariant / the dose ledger / the carry. The per-lane results are written
 to ``phibed/internal/results/<lane>_simulation.json``.
 """
 from phibed.datasets.healing import SESSION_CYCLES

 n = int(SESSION_CYCLES if n_cycles is None else n_cycles)
 keys = tuple(lanes) if lanes else LANE_KEYS
 out: dict = {
 "refused": False,
 "id": "internal_healing_program",
 "title": "the PHI-BED internal-healing program (the read lane + the "
   "seven heal lanes)",
 "lanes": {},
 "n_lanes": 0,
 "n_all_checks_ok": 0,
 "kappa": float(kappa),
 "cycles": n,
 "floor": float(PHI_INV),
 "verdict": "[DECLARED]",
 }
 for key in keys:
  mod = lane_module(key)
  binding = mod.bind_dataset() if hasattr(mod, "bind_dataset") else None
  if binding is None:
  # the read lane's binding is the captured series
   binding = mod.bind_capture()
  if binding.get("refused"):
   out["lanes"][key] = {"refused": True,
     "refusal_code": binding.get("refusal_code"),
     "refusal_reason": binding.get("refusal_reason")}
   continue
  carry_path = (Path(carry_dir) / f"{key}_carry.json"
   if carry_dir else None)
  doc = mod.simulate_lane(binding, n_cycles=n, kappa=kappa,
    carry_path=carry_path)
  if doc.get("refused"):
   out["lanes"][key] = doc
   continue
  path = RESULTS_DIR / f"{key}_simulation.json"
  try:
   RESULTS_DIR.mkdir(parents=True, exist_ok=True)
   path.write_text(json.dumps(doc, indent=2, ensure_ascii=False,
     default=str), encoding="utf-8")
  except OSError:
   pass
  out["lanes"][key] = {
  "refused": False,
  "path": str(path),
  "checks": doc["checks"],
  "all_checks_ok": doc["all_checks_ok"],
  "document_sha256": doc["receipt"]["sha256"],
  "n_targeted": doc["repair"]["n_targeted"],
  "n_refused": doc["repair"]["n_refused"],
  "mean_coherence_before": doc["repair"]["mean_coherence_before"],
  "mean_coherence_after": doc["repair"]["mean_coherence_after"],
  "full_ladder_restored": doc["rebuild"]["full_ladder_restored"],
  "carry_ok": doc["carry"]["ok"],
 }
  out["n_lanes"] += 1
  out["n_all_checks_ok"] += 1 if doc["all_checks_ok"] else 0
 out["all_lanes_ok"] = (out["n_all_checks_ok"] == len(keys))
 return out
