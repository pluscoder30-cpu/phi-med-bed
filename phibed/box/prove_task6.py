# -*- coding: utf-8 -*-
"""
phibed/box/prove_task6.py — the Task 6 proving test (BUILD_PLAN Task 6, PT4b).

Runs, against the BUILT box receipt (phibed/box/receipt.py):
 * the S4 box_grid registered falsifier (7/7);
 * the corporate A8 budget-receipt row;
 * the BUILT D-cap receipt:
  - D <= 0.436737 over the person-sized voxel set before EMIT;
  - the receipt carries the WAV PCM payload SHA-256;
  - the receipt is SEALED (the phibed chain) and WAV-BOUND;
  - a decoherent room trips the guard (C_vacuum=0.5 -> D=0.495933 >
  D_cap -> EMIT refused);
  - the D-cap is a 2D-solver-backed projection, declared as such;
  - the D-cap category mapping is stated (the 05-doc box-receipt model,
  not 3D-008's literal ratio-distance density).

Writes phibed/box/prove_task6_results.json. A FAIL is a result.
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

from phibed.box.receipt import ( # noqa: E402
 issue_box_receipt, decoherent_room_guard, verify_box_receipt,
 SOLVER_NAME, D_CAP_CATEGORY_MAPPING, ZERO_FORCING_V2, LAW_2900_DEVIATION,
)
from phibed import D_CAP, C_CRIT # noqa: E402
from corporate.budget_receipt import run_a8 # noqa: E402
from _common import finalize, pcm_payload_sha256 # noqa: E402

RESULTS = _HERE / "prove_task6_results.json"
WAV = CAMPAIGN / "wave" / "PHI_ONE_MASTER.wav"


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

 # ---- the BUILT D-cap receipt ------------------------------------------
 d = issue_box_receipt(wav_path=WAV)
 assertions.append(A(
  "PT4b_D_cap_holds_over_the_voxel_set_before_EMIT",
  {"D <= D_cap": D_CAP},
  {"D": d["D"], "D_cap": D_CAP, "n_voxel_cells": d["n_voxel_cells"]},
  d["allowed"] and d["D"] <= D_CAP,
  f"phi_fdtd-2D-TMz over {d['n_voxel_cells']} voxel cells: "
  f"D = {d['D']:.6f} <= {D_CAP:.6f}"))
 assertions.append(A(
  "PT4b_receipt_is_sealed_and_verifies",
  True, d["verify"]["ok"], d["verify"]["ok"],
  f"seq={d['receipt']['seq']} alg={d['receipt']['attestation']['alg']} "
  f"schema={d['receipt']['schema']}"))
 wav_sha = pcm_payload_sha256(WAV)
 assertions.append(A(
  "PT4b_receipt_carries_the_wav_pcm_payload_sha256",
  {"kind": "wave", "sha256": wav_sha},
  d["receipt"]["input"],
  d["receipt"]["input"] == {"kind": "wave", "sha256": wav_sha},
  "the receipt is WAV-bound (gate-4(b))"))
 assertions.append(A(
  "PT4b_receipt_is_independently_verifiable",
  True,
  verify_box_receipt(d["receipt"], wav_sha)["ok"],
  verify_box_receipt(d["receipt"], wav_sha)["ok"],
  "an independent verify re-checks the schema, hash, signature, and "
  "the input binding"))

 # ---- the decoherent room trips the guard ------------------------------
 bad = decoherent_room_guard(wav_path=WAV)
 assertions.append(A(
  "PT4b_decoherent_room_trips_the_guard",
  {"D > D_cap": True, "EMIT": "REFUSED"},
  {"D": bad["D"], "D_cap": D_CAP, "allowed": bad["allowed"],
   "emit_refused": bad["emit_refused"]},
  bad["D"] > D_CAP and bad["allowed"] is False
  and bad["emit_refused"] is True,
  f"C_vacuum=0.5 -> D = {bad['D']:.6f} > {D_CAP:.6f} -> EMIT refused "
  f"(expected ~{bad['expected_D']:.6f})"))
 assertions.append(A(
  "PT4b_decoherent_room_D_matches_the_S4_measured_value",
  bad["expected_D"], round(bad["D"], 6),
  abs(bad["D"] - bad["expected_D"]) <= 1e-6,
  f"the built grid's decoherent D = {bad['D']:.6f} matches the S4 "
  f"registered value {bad['expected_D']:.6f}"))

 # ---- the solver declaration + the category mapping -------------------
 assertions.append(A(
  "PT4b_D_cap_is_a_2D_solver_backed_projection_declared",
  SOLVER_NAME,
  d["receipt"]["report"]["solver"],
  d["receipt"]["report"]["solver"] == SOLVER_NAME
  and "2D-solver-backed projection" in d["receipt"]["report"][
   "solver_declaration"],
  d["receipt"]["report"]["solver_declaration"]))
 assertions.append(A(
  "PT4b_D_cap_category_mapping_stated",
  "05-doc box-receipt model (not 3D-008 literal ratio-distance density)",
  D_CAP_CATEGORY_MAPPING["model"],
  "05-doc box-receipt model" in D_CAP_CATEGORY_MAPPING["model"]
  and "3D-008" in D_CAP_CATEGORY_MAPPING["not"],
  D_CAP_CATEGORY_MAPPING["computed"]))
 assertions.append(A("PT4b_zero_forcing_spoken_as_V2", "V2",
      ZERO_FORCING_V2.split(":")[0],
      ZERO_FORCING_V2.startswith("V2 STATEMENT"),
      "05:99,131 — multi-output playback does not exist in "
      "wave mode"))
 assertions.append(A("PT4b_no_phi_array_gain_claim", "REFUTED",
      "REFUTED" if "REFUTED" in LAW_2900_DEVIATION
      else "claimed",
      "REFUTED" in LAW_2900_DEVIATION,
      "Law 2900 phi-array gain is refuted "
      "(em_feild_results.json:49-51,61); no gain claimed"))

 n_pass = sum(1 for a in assertions if a["pass"])
 data = {
  "id": "prove_task6",
  "title": "Task 6 (PT4b) proving test — the D-cap box receipt",
  "registered_falsifiers": {
   "s4_box_grid": s4,
   "a8": {"pass": a8["pass"], "n_pass": a8["n_pass"],
     "n_assertions": a8["n_assertions"]},
  },
  "d_cap_receipt": {
   "D": d["D"], "D_cap": D_CAP, "C_crit": C_CRIT,
   "solver": d["solver"], "n_voxel_cells": d["n_voxel_cells"],
   "receipt_hash": d["receipt"]["hash"],
   "receipt_input": d["receipt"]["input"],
   "verify_ok": d["verify"]["ok"],
  },
  "decoherent_room": {"D": bad["D"], "D_cap": D_CAP,
       "allowed": bad["allowed"],
       "emit_refused": bad["emit_refused"],
       "expected_D": bad["expected_D"]},
  "elapsed_s": time.time() - t_start,
  "assertions": assertions,
  "n_assertions": len(assertions),
  "n_pass": n_pass,
  "pass": n_pass == len(assertions),
 }
 RESULTS.write_text(json.dumps(data, indent=2, ensure_ascii=False),
      encoding="utf-8")
 print(f"[prove_task6] {'PASS' if data['pass'] else 'FAIL'} "
   f"({n_pass}/{len(assertions)} assertions)")
 for a in assertions:
  print(f" {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
 return data


if __name__ == "__main__":
 main()
