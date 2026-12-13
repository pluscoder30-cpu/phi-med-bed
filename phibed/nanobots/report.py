# -*- coding: utf-8 -*-
"""
phibed/nanobots/report.py — the per-structure NANOBOT REPORT.

The report is the mission's human/machine reading: one row per structure (the
body's 10 rungs — the scale cascade molecular -> structural -> organ), each
carrying the original digit, the splice digit, the HEALED digit, the heal
delta, the coherence before/after, and the never-zero floor. The report's
verdict is [DECLARED] — the heal is the field's coherence restoration toward
C_target (Law 206).

The honesty: every channel reads a floor, never a null (Law 171); the reading
is the LIVE ear reading; the splice is the DECLARED rung-level
digit edit; the re-coherence is the corpus's DECLARED saturating model.
"""
from __future__ import annotations

from phibed.nanobots.registry import COHERENCE_FLOOR
from phibed.nanobots.mission import R2_NANOBOT_NO_TEMPLATE_REFUSED


def build_nanobot_report(mission: dict) -> dict:
 """The per-structure nanobot report (the mission's reading).

 A refused mission (no person's DBW) is carried as a refused report — never
 an invented report (Law 171).
 """
 if mission.get("refused"):
  return {
   "id": "nanobot-mission-report",
   "refused": True,
   "refusal_code": mission.get("refusal_code",
          R2_NANOBOT_NO_TEMPLATE_REFUSED),
   "refusal_reason": mission.get("refusal_reason"),
   "structures": [],
   "healed_digits": [],
   "heal_deltas": [],
   "floor": COHERENCE_FLOOR,
   "verdict": "[DECLARED]",
   "declaration": _declaration(),
  }
 rows = []
 for s in mission["structures"]:
  rows.append({
   "rung": int(s["rung"]),
   "role": s["role"],
   "scale": s["scale"],
   "digit": int(s["digit"]),
   "splice_digit": int(s["splice_digit"]),
   "healed_digit": int(s["healed_digit"]),
   "coherence": float(s["coherence"]),
   "coherence_after_splice": float(s["coherence_after_splice"]),
   "c_restored": float(s["c_restored"]),
   "heal_delta": float(s["heal_delta"]),
   "targeted": bool(s["targeted"]),
   "refused": bool(s["refused"]),
   "reason": s["reason"],
   "floor": float(s["floor"]),
   "verdict": s["verdict"],
  })
 return {
  "id": "nanobot-mission-report",
  "title": "the quantized nanobot mission — the per-structure report",
  "person_id": mission["person_id"],
  "n_structures": mission["n_structures"],
  "n_targeted": mission["n_targeted"],
  "n_refused": mission["n_refused"],
  "read": ("the per-structure coherence = the field's rung-lane reading "
     "(phibed/readouts.py::_rung_lane — the reading "
     "phibed/diagnoses/readout.py reads) weighted by the person's "
     "DBW digit's carrier digit/9 (the register's coherence model); "
     "the reading is matched against the person's template by the "
     "Law-190 coherence projection <reading|template>^2"),
  "recognition": mission.get("recognition"),
  "structures": rows,
  "healed_digits": [int(r["healed_digit"]) for r in rows],
  "heal_deltas": [float(r["heal_delta"]) for r in rows],
  "floor": float(mission["floor"]),
  "template": mission["template"],
  "constants": mission["constants"],
  "verdict": "[DECLARED]",
  "law": mission["law"],
  "declaration": _declaration(),
 }


def _declaration() -> str:
 """The honesty: the report's declarations + the floor + the no-cure line."""
 return (
  "the report is the quantized nanobot mission's per-structure reading: "
  "one row per body structure (the COMPENDIUM_LADDER rungs; the scale "
  "cascade molecular -> structural -> organ), each carrying the original "
  "digit, the splice digit, the healed digit, the heal delta, and the "
  "never-zero floor; "
  "the healed digit is read off the healed coherence (1-9, no zero — "
  "the DBW codec carries no digit 0, Law 171); "
  "the heal delta is C_restored - C_spliced (the field's coherence "
  "restoration toward C_target = 0.95, Law 206); "
  "the floor is never zero (Law 171: every channel reads a floor, never "
  "a null); "
  "the verdict is [DECLARED] — the heal is the field's coherence "
  "restoration, "
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.seed import LiveEarModel, build_seed_readout
 from phibed.nanobots.mission import run_mission
 out = build_seed_readout(live_ear=LiveEarModel())
 rep = build_nanobot_report(run_mission(out["person"]))
 print(f"{rep['title']}: {rep['n_structures']} structures, "
   f"{rep['n_targeted']} targeted, verdict {rep['verdict']}")
 for r in rep["structures"]:
  print(f" rung {r['rung']} {r['scale']:<10} {r['digit']} -> "
    f"{r['splice_digit']} -> {r['healed_digit']} "
    f"heal {r['heal_delta']:+.6f}")
