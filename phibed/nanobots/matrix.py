# -*- coding: utf-8 -*-
"""
phibed/nanobots/matrix.py — the TREATMENT x DIAGNOSIS MATRIX + the report.

The full matrix: the five treatment modes (the rows: the decoherence-repair /
the digit-splice / the protect / the scale cascade / the template-restore)
x EVERY diagnosis source (the columns: the 22 ICD-10-CM chapters + the
ClinVar pathogenic/benign + the five dataset cohorts + the viral lane + the
unknown signature). Every cell carries the healed digits + the heal delta +
the never-zero floor + the guard's refusal.

The matrix is built by running the diagnosis-driven mission
(``treatments.run_treatment_mission``) once per diagnosis, then pivoting the
five treatment results into the rows. The report is the machine reading
(``build_matrix_report``) + the markdown (``build_matrix_markdown``).

The honesty: the reading is the DECLARED LiveEarModel / coupling reading; the
heal is the field's coherence restoration toward C_target (Law 195/206),
; the floor is the phi-ground phi^-1 (Law 171),
never zero. The verdict is [DECLARED].
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES
from phibed.nanobots.treatments import (
 DIAGNOSIS_SOURCES, FLOOR, TREATMENT_KEYS, TREATMENTS, declaration,
 diagnosis_set, run_treatment_mission)

# HOOKUP (Piece 15, map row H24): the matrix's cell counts run from the
# created NanoAssemblyGraph (Board P-031, CREATED-RUN at its label) —
# the created tree's parent is placed first on PYTHONPATH, ahead of the
# working tree, so this import binds the created tree; the counts decided
# in build_treatment_matrix (each treatment row's n / n_ok / n_refused
# and the matrix's n_treatments / n_diagnoses / n_cells / n_ok /
# n_refused) are graph_count / graph_total read-backs at their deciding
# sites. The matrix's float quantities (the per-cell heal deltas and
# their float sums) carry no quantity on NanoAssemblyGraph's integer
# surface and stand in this file's own forms at their labels;
# build_matrix_report's counts are pass-throughs of the matrix's own
# read-backs, carried at their labels.
import nanoassemblygraph


# ---------------------------------------------------------------------------
# The matrix
# ---------------------------------------------------------------------------
def build_treatment_matrix(person: dict, diagnoses: list[dict] | None = None,
       treatments: tuple[str, ...] = TREATMENT_KEYS,
       n_cycles: int = SESSION_CYCLES, gamma: float = GAMMA,
       c_target: float = C_TARGET, c_crit: float = C_CRIT,
       cascade_treatment: str = "decoherence_repair") -> dict:
 """The treatment x diagnosis matrix (the five modes x every diagnosis).

 The mission runs once per diagnosis (all five modes), then the results are
 pivoted into the treatment rows. A refused diagnosis (an unknown source /
 code) is carried as a refused cell — never dropped (absent is spoken, Law
 171).
 """
 dxs = diagnoses if diagnoses is not None else diagnosis_set()
 missions = [
  run_treatment_mission(
   person, dx, treatments=treatments, n_cycles=n_cycles, gamma=gamma,
   c_target=c_target, c_crit=c_crit,
   cascade_treatment=cascade_treatment)
  for dx in dxs
 ]
 rows: list[dict] = []
 for key in treatments:
  spec = TREATMENTS[key]
  cells: list[dict] = []
  for dx, mission in zip(dxs, missions):
   if mission.get("refused"):
    cells.append({
     "treatment": key,
     "diagnosis": {
      "source": dx.get("source"), "key": dx.get("key"),
      "label": dx.get("label"), "rungs": [],
     },
     "ok": False, "refused": True,
     "code": mission.get("refusal_code"),
     "n": 0, "n_refused": 0, "healed_digits": [],
     "heal_delta": 0.0, "floor": FLOOR,
    })
    continue
   res = mission["treatments"][key]
   cells.append({
    "treatment": key,
    "diagnosis": {
     "source": dx["source"], "key": dx["key"],
     "label": dx["label"], "rungs": list(dx["rungs"]),
     "reading": float(dx["reading"]),
    },
    "ok": bool(res["ok"]), "refused": bool(res["refused"]),
    "code": res.get("code"),
    "n": int(res["n"]), "n_refused": int(res["n_refused"]),
    "healed_digits": [int(d) for d in res["healed_digits"]],
    "heal_delta": float(res["heal_delta"]),
    "floor": float(res["floor"]),
   })
  n_refused = nanoassemblygraph.graph_count(
   [1 for c in cells if c["refused"]])
  rows.append({
   "treatment": key,
   "mode": spec["mode"],
   "rungs": spec["rungs"],
   "guard": spec["guard"],
   "law": spec["law"],
   "cells": cells,
   "n": nanoassemblygraph.graph_count(cells),
   "n_ok": nanoassemblygraph.graph_count(
    [c for c in cells if not c["refused"]]),
   "n_refused": n_refused,
   "heal_delta": sum(c["heal_delta"] for c in cells),
   "floor": FLOOR,
  })
 n_cells = nanoassemblygraph.graph_total([r["n"] for r in rows])
 n_refused = nanoassemblygraph.graph_total(
  [r["n_refused"] for r in rows])
 return {
  "id": "nanobot-treatment-matrix",
  "title": ("the nanobot treatment matrix — the five treatment modes x "
     "every diagnosis source"),
  "person_id": person["person_id"],
  "refused": False,
  "treatments": rows,
  "diagnoses": [
   {"source": d["source"], "key": d["key"], "label": d["label"],
    "rungs": list(d["rungs"]), "reading": float(d["reading"]),
    "floor": FLOOR}
   for d in dxs
  ],
  "n_treatments": nanoassemblygraph.graph_count(rows),
  "n_diagnoses": nanoassemblygraph.graph_count(dxs),
  "n_cells": n_cells,
  "n_ok": nanoassemblygraph.graph_count(
   [c for r in rows for c in r["cells"] if not c["refused"]]),
  "n_refused": n_refused,
  "sources": list(DIAGNOSIS_SOURCES),
  "floor": FLOOR,
  "constants": {
   "PHI": PHI, "C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "GAMMA": float(gamma), "SESSION_CYCLES": int(n_cycles),
   "FLOOR": FLOOR,
  },
  "verdict": "[DECLARED]",
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression) / Law 184 (the self-similarity) / "
    "Law 171 (the never-zero floor)"),
  "declaration": declaration(),
 }


# ---------------------------------------------------------------------------
# The report
# ---------------------------------------------------------------------------
def build_matrix_report(matrix: dict) -> dict:
 """The machine reading of the matrix (one row per treatment x diagnosis)."""
 rows: list[dict] = []
 for treatment in matrix["treatments"]:
  for cell in treatment["cells"]:
   rows.append({
    "treatment": cell["treatment"],
    "source": cell["diagnosis"]["source"],
    "diagnosis": cell["diagnosis"]["key"],
    "label": cell["diagnosis"]["label"],
    "rungs": list(cell["diagnosis"]["rungs"]),
    "ok": bool(cell["ok"]),
    "refused": bool(cell["refused"]),
    "code": cell.get("code"),
    "n": int(cell["n"]),
    "n_refused": int(cell["n_refused"]),
    "healed_digits": [int(d) for d in cell["healed_digits"]],
    "heal_delta": float(cell["heal_delta"]),
    "floor": float(cell["floor"]),
   })
 return {
  "id": "nanobot-treatment-matrix",
  "title": matrix["title"],
  "person_id": matrix["person_id"],
  "n_treatments": matrix["n_treatments"],
  "n_diagnoses": matrix["n_diagnoses"],
  "n_cells": matrix["n_cells"],
  "n_ok": matrix["n_ok"],
  "n_refused": matrix["n_refused"],
  "treatments": [
   {"treatment": t["treatment"], "mode": t["mode"],
    "rungs": t["rungs"], "guard": t["guard"], "law": t["law"],
    "n": t["n"], "n_ok": t["n_ok"], "n_refused": t["n_refused"],
    "heal_delta": t["heal_delta"], "floor": t["floor"]}
   for t in matrix["treatments"]
  ],
  "diagnoses": matrix["diagnoses"],
  "rows": rows,
  "sources": matrix["sources"],
  "floor": matrix["floor"],
  "constants": matrix["constants"],
  "verdict": "[DECLARED]",
  "law": matrix["law"],
  "declaration": matrix["declaration"],
 }


def _fmt(value, digits: int = 6) -> str:
 """A compact cell value (the markdown's number formatting)."""
 if value is None:
  return "—"
 if isinstance(value, float):
  return f"{value:.{digits}f}"
 return str(value)


def build_matrix_markdown(matrix: dict) -> str:
 """The markdown report: the provenance + the full treatment x diagnosis
 matrix + the honest verdict."""
 lines: list[str] = []
 add = lines.append
 add("# PHI-BED NANOBOT TREATMENT MATRIX")
 add("")
 add(f"**Status:** the treatment x diagnosis matrix · the verdict "
  f"**[DECLARED]**")
 add(f"**Lane:** `phibed/nanobots/treatments.py` + "
  f"`phibed/nanobots/matrix.py` — the five treatment modes x every "
  f"diagnosis source")
 add(f"**Person:** `{matrix['person_id']}` · the DECLARED saturating "
  f"generation (Law 206)")
 add("")
 add("## 0. THE CONSTANTS + THE DECLARATIONS")
 add("")
 c = matrix["constants"]
 add(f"- PHI = {c['PHI']:.15g} · C_CRIT = {c['C_CRIT']:.6f} · "
  f"C_TARGET = {c['C_TARGET']:.2f} · GAMMA = {c['GAMMA']:.4f} · "
  f"SESSION_CYCLES = {c['SESSION_CYCLES']}")
 add(f"- The floor is the phi-ground **φ⁻¹ = "
  f"{matrix['floor']:.15g}** (Law 171), never zero.")
 add(f"- The verdict is **[DECLARED]** — the heal is the field's "
  f"coherence restoration toward C_target.")
 add("")
 add("## 1. THE FIVE TREATMENT MODES")
 add("")
 add("| Treatment | Mode | Rungs | Guard | Law |")
 add("|---|---|---|---|---|")
 for t in matrix["treatments"]:
  rungs = (", ".join(str(r) for r in t["rungs"])
     if isinstance(t["rungs"], tuple) else str(t["rungs"]))
  add(f"| `{t['treatment']}` | {t['mode']} | {rungs} | {t['guard']} | "
   f"{t['law']} |")
 add("")
 add("## 2. THE FULL MATRIX (the treatments x the diagnoses)")
 add("")
 add(f"**{matrix['n_treatments']} treatments x {matrix['n_diagnoses']} "
  f"diagnoses = {matrix['n_cells']} cells** "
  f"({matrix['n_ok']} ok · {matrix['n_refused']} refused).")
 add("")
 add("| Treatment | Source | Diagnosis | Rungs | ok | refused | n | "
  "n_ref | heal_delta | healed_digits |")
 add("|---|---|---|---|---|---|---|---|---|---|")
 for t in matrix["treatments"]:
  for cell in t["cells"]:
   rungs = ", ".join(str(r) for r in cell["diagnosis"]["rungs"]) or "—"
   digits = (", ".join(str(d) for d in cell["healed_digits"])
      if cell["healed_digits"] else "—")
   add(f"| `{cell['treatment']}` | {cell['diagnosis']['source']} | "
    f"{cell['diagnosis']['key']} | {rungs} | "
    f"{'✓' if cell['ok'] else '—'} | "
    f"{'REFUSED' if cell['refused'] else '—'} | "
    f"{cell['n']} | {cell['n_refused']} | "
    f"{_fmt(cell['heal_delta'])} | {digits} |")
 add("")
 add("## 3. THE HONEST VERDICT")
 add("")
 add(f"The matrix covers **{matrix['n_treatments']} treatment modes** x "
  f"**{matrix['n_diagnoses']} diagnoses** — the 22 ICD-10-CM chapters, "
  f"the ClinVar pathogenic/benign, the five dataset cohorts, the viral "
  f"lane, and the unknown signature. Every cell carries the healed "
  f"digits + the heal delta + the never-zero floor + the guard's "
  f"refusal. The reading is the DECLARED LiveEarModel / coupling "
  f"reading (read off the live wave-ear readback + the "
  f"sourced tables); the heal is the "
  f"field's coherence restoration toward C_target = 0.95 (Law 195/206), "
  f". The floor is the phi-ground φ⁻¹ "
  f"(Law 171), never zero. The verdict is [DECLARED].")
 add("")
 return "\n".join(lines)


def main() -> int:
 """The CLI: ``python -m phibed.nanobots.matrix`` — the full matrix + the
 markdown report (written to ``NANOBOT_TREATMENT_MATRIX.md``)."""
 from pathlib import Path

 from phibed.register.seed import LiveEarModel, build_seed_readout
 out = build_seed_readout(live_ear=LiveEarModel())
 mx = build_treatment_matrix(out["person"])
 rep = build_matrix_report(mx)
 md = build_matrix_markdown(mx)
 path = Path(__file__).resolve().parents[2] / "NANOBOT_TREATMENT_MATRIX.md"
 path.write_text(md, encoding="utf-8")
 print("=" * 78)
 print("PHI-BED NANOBOT TREATMENT LANE — the matrix")
 print("=" * 78)
 print(f"person: {mx['person_id']}")
 print(f"matrix: {mx['n_treatments']} treatments x {mx['n_diagnoses']} "
   f"diagnoses = {mx['n_cells']} cells "
   f"({mx['n_ok']} ok, {mx['n_refused']} refused)")
 for t in mx["treatments"]:
  print(f" {t['treatment']:<20} n={t['n']:<3} ok={t['n_ok']:<3} "
    f"refused={t['n_refused']:<3} delta={t['heal_delta']:+.6f}")
 print(f"floor: {mx['floor']:.15g} (the phi-ground, Law 171)")
 print(f"verdict: {mx['verdict']}")
 print(f"wrote {path}")
 return 0


if __name__ == "__main__": # pragma: no cover
 raise SystemExit(main())
