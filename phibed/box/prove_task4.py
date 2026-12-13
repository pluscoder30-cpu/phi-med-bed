# -*- coding: utf-8 -*-
"""
phibed/box/prove_task4.py — the Task 4 proving test (BUILD_PLAN Task 4).

Runs, against the BUILT box (phibed/box/):
 * the S4 box_grid registered falsifier (7/7);
 * the corporate A8 budget-receipt row;
 * the BUILT lock: the O7 counting cases (box claim only with >= 3 anchors
 and >= 2 stationary CSI reflectors) and lock loss -> hold-envelope +
 floors-continue (never a hard reset);
 * the BUILT grid: the phi_fdtd-2D-TMz voxel D-cap projection (D <= 0.436737),
 the declared solver, the D-cap category mapping, the zero-forcing V2
 statement, and the Law 2900 deviation (no phi-array gain).

Writes phibed/box/prove_task4_results.json. A FAIL is a result.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

_HERE = Path(__file__).resolve().parent   # phibed/box
_PHIBED = _HERE.parent       # phibed/
CAMPAIGN = _PHIBED.parent      # the campaign root
for _p in (str(_PHIBED), str(CAMPAIGN), str(CAMPAIGN / "battery"),
   str(CAMPAIGN / "gen"), str(CAMPAIGN / "SIMS")):
 if _p not in sys.path:
  sys.path.insert(0, _p)

from phibed.box import ( # noqa: E402
 LockSource, BoxLock, O7_CASES, VoxelGrid, SOLVER_NAME,
 D_CAP_CATEGORY_MAPPING, ZERO_FORCING_V2, LAW_2900_DEVIATION,
)
from phibed import D_CAP # noqa: E402
from corporate.budget_receipt import run_a8 # noqa: E402
from _common import finalize # noqa: E402

RESULTS = _HERE / "prove_task4_results.json"


def A(name, expected, actual, ok, detail=""):
 return {"name": name, "expected": expected, "actual": actual,
   "pass": bool(ok), "detail": detail}


def run_sim_sandbox(script_name: str) -> dict:
 sims = CAMPAIGN / "SIMS"
 tmp = Path(tempfile.mkdtemp(prefix="phibed_sims_"))
 sandbox = tmp / "SIMS"
 shutil.copytree(sims, sandbox)
 p = subprocess.run([sys.executable, str(sandbox / script_name)],
      capture_output=True, text=True, cwd=str(sandbox))
 shutil.rmtree(tmp, ignore_errors=True)
 return {"stdout": p.stdout.strip(), "stderr": p.stderr.strip(),
   "returncode": p.returncode}


def _sim_verdict(out: str) -> tuple[bool, str]:
 for line in reversed(out.splitlines()):
  if "] PASS" in line or "] FAIL" in line:
   return ("PASS" in line), line
 return False, out


def _sources(n_csi: int, n_uwb: int, n_manual: int) -> list:
 out = []
 for i in range(n_csi):
  out.append(LockSource("csi", f"csi-{i}", stationary=True))
 for i in range(n_uwb):
  out.append(LockSource("uwb", f"uwb-{i}", stationary=True))
 for i in range(n_manual):
  out.append(LockSource("manual", f"manual-{i}", stationary=False))
 return out


def main() -> dict:
 assertions: list = []
 t_start = time.time()

 # ---- the registered falsifiers ----------------------------------------
 s4 = run_sim_sandbox("s4_box_grid.py")
 s4_ok, s4_line = _sim_verdict(s4["stdout"])
 assertions.append(A("S4_box_grid_registered_falsifier_7/7", "7/7 PASS",
      s4_line, s4_ok and "(7/7" in s4_line, s4["stdout"]))

 a8 = finalize(run_a8())
 assertions.append(A("A8_budget_receipt_corporate_row", "PASS",
      f"{a8['n_pass']}/{a8['n_assertions']}",
      a8["pass"], "the 3D-008 D-cap receipt row"))

 # ---- the BUILT lock: the O7 counting ----------------------------------
 lock_rows = []
 for n_csi, n_uwb, n_man, expected, label in O7_CASES:
  lock = BoxLock()
  st = lock.update(_sources(n_csi, n_uwb, n_man))
  lock_rows.append({"case": label, "expected_box_claim": expected,
       "actual_box_claim": st["box_claim"],
       "n_anchor_class": st["n_anchor_class_sources"],
       "n_stationary_csi": st["n_stationary_csi"],
       "pass": st["box_claim"] == expected})
 assertions.append(A(
  "PT4a_lock_O7_box_claim_requires_3_anchors_and_2_csi",
  len(O7_CASES), sum(1 for r in lock_rows if r["pass"]),
  all(r["pass"] for r in lock_rows), lock_rows))

 # ---- the BUILT lock: lock loss -> hold + floors (never a hard reset) ---
 lock = BoxLock()
 lock.update(_sources(3, 0, 1))
 had_claim = lock.box_claim
 st = lock.lock_loss()
 assertions.append(A(
  "PT4a_lock_loss_holds_envelope_and_continues_floors",
  {"hold_envelope": True, "floors_continue": True, "hard_reset": False},
  {"hold_envelope": st["hold_envelope"],
   "floors_continue": st["floors_continue"],
   "locked": st["locked"], "box_claim": st["box_claim"]},
  had_claim and st["hold_envelope"] is True
  and st["floors_continue"] is True
  and st["locked"] is False and st["box_claim"] is False,
  "lock loss holds the envelope and continues the phi-ground floors; "
  "never a hard reset (R7, 05:127)"))

 # ---- the BUILT grid: the phi_fdtd-2D-TMz voxel D-cap projection -------
 grid = VoxelGrid()
 receipt = grid.d_cap_receipt()
 assertions.append(A(
  "PT4a_grid_D_cap_holds_over_the_voxel_set",
  {"D_mean <= D_cap": D_CAP},
  {"D_mean": receipt["D_mean"], "D_cap": D_CAP,
   "n_voxel_cells": receipt["n_voxel_cells"]},
  receipt["pass"] and receipt["D_mean"] <= D_CAP,
  f"phi_fdtd-2D-TMz over {receipt['n_voxel_cells']} voxel cells: "
  f"D = {receipt['D_mean']:.6f} <= {D_CAP:.6f}"))
 assertions.append(A("PT4a_grid_solver_declared_2D_TMz", SOLVER_NAME,
      receipt["solver"], receipt["solver"] == SOLVER_NAME,
      "MAP.md R9/O6: the voxel D-cap is a 2D-solver-backed "
      "projection until a 3D solver exists"))
 assertions.append(A(
  "PT4a_grid_D_cap_category_mapping_stated",
  "05-doc box-receipt model (not 3D-008 literal ratio-distance density)",
  D_CAP_CATEGORY_MAPPING["model"],
  "05-doc box-receipt model" in D_CAP_CATEGORY_MAPPING["model"]
  and "3D-008" in D_CAP_CATEGORY_MAPPING["not"],
  D_CAP_CATEGORY_MAPPING["computed"]))
 assertions.append(A("PT4a_grid_zero_forcing_spoken_as_V2", "V2",
      ZERO_FORCING_V2.split(":")[0],
      ZERO_FORCING_V2.startswith("V2 STATEMENT"),
      "05:99,131 — multi-output playback does not exist in "
      "wave mode"))
 assertions.append(A("PT4a_grid_no_phi_array_gain_claim", "REFUTED",
      "REFUTED" if "REFUTED" in LAW_2900_DEVIATION else "claimed",
      "REFUTED" in LAW_2900_DEVIATION,
      "Law 2900 phi-array gain is refuted "
      "(em_feild_results.json:49-51,61); no gain claimed"))

 n_pass = sum(1 for a in assertions if a["pass"])
 data = {
  "id": "prove_task4",
  "title": "Task 4 (PT4a) proving test — the box lock + voxel D-cap grid",
  "registered_falsifiers": {
   "s4_box_grid": s4,
   "a8": {"pass": a8["pass"], "n_pass": a8["n_pass"],
     "n_assertions": a8["n_assertions"]},
  },
  "lock_rows": lock_rows,
  "lock_loss": st,
  "grid_receipt": receipt,
  "elapsed_s": time.time() - t_start,
  "assertions": assertions,
  "n_assertions": len(assertions),
  "n_pass": n_pass,
  "pass": n_pass == len(assertions),
 }
 RESULTS.write_text(json.dumps(data, indent=2, ensure_ascii=False),
      encoding="utf-8")
 print(f"[prove_task4] {'PASS' if data['pass'] else 'FAIL'} "
   f"({n_pass}/{len(assertions)} assertions)")
 for a in assertions:
  print(f" {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
 return data


if __name__ == "__main__":
 main()
