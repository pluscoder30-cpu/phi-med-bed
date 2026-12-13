# -*- coding: utf-8 -*-
"""
phibed/box/receipt.py — the D-cap box receipt (PT4b; BUILD_PLAN Task 6).

The receipt that must hold BEFORE EMIT (05_WAVE_CLI_DEVICE.md:134; PLAN.md
PT4b):

 * D <= 0.436737 over the person-sized voxel set (3D-008);
 * the receipt carries the WAV PCM payload SHA-256 (the gate-4(b) binding);
 * the receipt is SEALED (the phibed ES256 / SHA256-CHAIN chain) and
 WAV-BOUND (``input.kind = "wave"``);
 * a decoherent room trips the guard (C_vacuum = 0.5 -> D = 0.495933 >
 D_cap -> EMIT refused);
 * the D-cap is a **2D-solver-backed projection** (``phi_fdtd-2D-TMz``),
 declared as such in the receipt (MAP.md R9/O6).

D-CAP CATEGORY MAPPING (stated, SIMS §6 item 3): the ``D = 1 - C_fdtd`` here is
the **05-doc box-receipt model** (05:132), NOT 3D-008's literal ratio-distance
density. The mapping is carried in the receipt so the two are never conflated.
"""
from __future__ import annotations

import sys
from pathlib import Path

#: Direct-run bootstrap (the package import already resolves the campaign root).
_CAMPAIGN = Path(__file__).resolve().parents[2]
if str(_CAMPAIGN) not in sys.path:
 sys.path.insert(0, str(_CAMPAIGN))

from phibed import C_CRIT, D_CAP
from phibed.box.grid import (
 VoxelGrid, SOLVER_NAME, D_CAP_CATEGORY_MAPPING, ZERO_FORCING_V2,
 LAW_2900_DEVIATION,
)
from phibed.receipts.chain import (
 seal, verify_receipt, pcm_payload_sha256,
)

#: The built master (the emitter; the receipt is bound to its PCM payload).
DEFAULT_WAV = Path(__file__).resolve().parents[2] / "wave" / "PHI_ONE_MASTER.wav"

#: The carried sample wave (the SIMS S1 sample): the wave the package
#: itself carries in hand as its standing sample input -- the battery
#: lanes bind their sessions to this same file (``battery/_common.py``'s
#: ``S1_WAV``; ``battery/gate4_closures.py`` / ``battery/f_tests.py``
#: construct ``Session(wav_path=S1_WAV)``).
SAMPLE_WAV = (Path(__file__).resolve().parents[2] / "SIMS" / "results"
              / "s1_sample.wav")


def standing_wav_sha256(wav_path: Path) -> tuple:
 """The console's standing input binding for ``wav_path``.

 Returns ``(sha256, source)``. The binding is ALWAYS computed from the
 actual bytes of the wave the console stands on, at the point the
 console is built:

 * ``wav_path`` present -> its PCM payload SHA-256; the source names
   the master (the standing case).
 * ``wav_path`` ABSENT (the master is regenerable, not carried \u2014 the
   delivered package's standing) -> the PCM payload SHA-256 of the
   carried sample wave (``SAMPLE_WAV``), computed from that file's
   actual bytes, and the source SPEAKS the substitution (Law 171:
   absent is spoken, never silent). A console built on a desk without
   the master therefore seals WAV-bound receipts bound to the wave
   that is actually in hand, instead of carrying a silent ``None``
   into the receipt's input binding.
 * neither present -> ``(None, <spoken absence>)``; the receipt then
   seals report-only, in the chain's own grammar.
 """
 wav_path = Path(wav_path)
 if wav_path.exists():
  return pcm_payload_sha256(wav_path), f"wave:{wav_path}"
 if SAMPLE_WAV.exists():
  return pcm_payload_sha256(SAMPLE_WAV), (
   f"wave:{SAMPLE_WAV} (the carried S1 sample \u2014 the bound wave "
   f"{wav_path} is absent on this desk, spoken, Law 171)")
 return None, (f"no wave in hand: neither {wav_path} nor the carried "
               f"sample {SAMPLE_WAV} is present (spoken, Law 171)")

#: The decoherent-room fault (C_vacuum below C_crit) — the registered falsifier.
DECOHERENT_C_VACUUM = 0.5
#: The S4 measured D for the decoherent room (the guard's trip value).
DECOHERENT_D_EXPECTED = 0.495933


def compute_d_cap(grid: VoxelGrid | None = None) -> dict:
 """Run the voxel grid and return the raw D-cap projection result."""
 g = grid or VoxelGrid()
 r = g.run()
 r["solver"] = SOLVER_NAME
 r["C_crit"] = C_CRIT
 r["D_cap"] = D_CAP
 r["pass"] = r["D_mean"] <= D_CAP
 return r


def build_receipt(grid_result: dict, wav_sha: str,
     wav_path: Path | None = None) -> dict:
 """The D-cap receipt report (the sealed body; the model is classical)."""
 return {
  "schema": "phibed/dcap-receipt-v1",
  "provenance": "instrument",
  "model": {
   "name": "phibed_box_receipt",
   "version": "1.0.0",
   "calibration_id": "A8-3D-008-budget",
   "physics": "classical",
   "label": "[3D-008 D-cap receipt]",
   "method": "phi_fdtd-2D-TMz voxel projection",
  },
  "D": grid_result["D_mean"],
  "D_max": grid_result["D_max"],
  "D_cap": D_CAP,
  "C_crit": C_CRIT,
  "kappa": grid_result.get("kappa", 1.0),
  "c_vacuum": grid_result.get("c_vacuum", 0.7),
  "solver": SOLVER_NAME,
  "solver_declaration": grid_result.get(
   "solver_declaration",
   "2D-solver-backed projection (phi_fdtd-2D-TMz); a 3D solver is "
   "V2 (MAP.md R9/O6)"),
  # TRANCHE-3 GATE FIX (cheap minor): a synthetic D passed by a gate
  # test is a DECLARED FIXTURE, not a solver run — the receipt says so.
  "declared_fixture": bool(grid_result.get("declared_fixture", False)),
  "n_voxel_cells": grid_result["n_voxel_cells"],
  "pass": grid_result["D_mean"] <= D_CAP,
  "emit_allowed": grid_result["D_mean"] <= D_CAP,
  "category_mapping": D_CAP_CATEGORY_MAPPING,
  "zero_forcing": ZERO_FORCING_V2,
  "law_2900_deviation": LAW_2900_DEVIATION,
  "input": {"kind": "wave", "sha256": wav_sha},
  "wav_path": str(wav_path) if wav_path else None,
  "law": "3D-008: D <= 0.436737 over the voxel set before EMIT",
 }


def issue_box_receipt(grid: VoxelGrid | None = None,
      wav_path: Path | None = None,
      chain_file: Path | None = None,
      timestamp: float | None = None) -> dict:
 """Compute the D-cap, seal the receipt, and return the guard verdict.

 ``allowed`` is the EMIT gate: ``D <= D_cap``. A decoherent room trips the
 guard (``allowed = False``) and the receipt records the refusal — EMIT is
 never allowed on a failed D-cap.
 """
 wav_path = Path(wav_path) if wav_path else DEFAULT_WAV
 wav_sha = pcm_payload_sha256(wav_path)
 result = compute_d_cap(grid)
 report = build_receipt(result, wav_sha, wav_path)
 receipt = seal(report, chain_file=chain_file, timestamp=timestamp,
     input_sha256=wav_sha)
 allowed = bool(report["pass"])
 return {
  "allowed": allowed,
  "D": report["D"],
  "D_cap": D_CAP,
  "C_crit": C_CRIT,
  "solver": SOLVER_NAME,
  "solver_declaration": report["solver_declaration"],
  "n_voxel_cells": report["n_voxel_cells"],
  "wav_sha256": wav_sha,
  "receipt": receipt,
  "verify": verify_receipt(receipt, expected_input_sha256=wav_sha),
  "grid_result": result,
  "category_mapping": D_CAP_CATEGORY_MAPPING,
  "zero_forcing": ZERO_FORCING_V2,
  "law_2900_deviation": LAW_2900_DEVIATION,
 }


def verify_box_receipt(receipt: dict, expected_input_sha256: str) -> dict:
 """Independently verify a sealed D-cap receipt (the gate-4(b) binding)."""
 return verify_receipt(receipt, expected_input_sha256=expected_input_sha256)


def decoherent_room_guard(wav_path: Path | None = None) -> dict:
 """The registered falsifier: a decoherent room trips the D-cap guard.

 ``C_vacuum = 0.5 < C_crit`` -> ``D = 0.495933 > D_cap`` -> EMIT refused.
 """
 wav_path = Path(wav_path) if wav_path else DEFAULT_WAV
 wav_sha = pcm_payload_sha256(wav_path)
 grid = VoxelGrid(c_vacuum=DECOHERENT_C_VACUUM)
 result = compute_d_cap(grid)
 report = build_receipt(result, wav_sha, wav_path)
 return {
  "allowed": bool(report["pass"]),
  "D": report["D"],
  "D_cap": D_CAP,
  "c_vacuum": DECOHERENT_C_VACUUM,
  "expected_D": DECOHERENT_D_EXPECTED,
  "emit_refused": report["D"] > D_CAP,
  "receipt": seal(report, timestamp=1700000000.0, input_sha256=wav_sha),
  "grid_result": result,
 }


class BoxReceipt:
 """The BOX session gate's earned state (the D-cap receipt)."""

 def __init__(self, wav_path: Path | None = None):
  self.wav_path = Path(wav_path) if wav_path else DEFAULT_WAV
  self.receipt: dict | None = None
  self.allowed: bool = False
  self.D: float | None = None
  self.detail: dict | None = None

 def issue(self, grid: VoxelGrid | None = None,
    chain_file: Path | None = None,
    timestamp: float | None = None) -> dict:
  d = issue_box_receipt(grid=grid, wav_path=self.wav_path,
        chain_file=chain_file, timestamp=timestamp)
  self.receipt = d["receipt"]
  self.allowed = d["allowed"]
  self.D = d["D"]
  self.detail = d
  return d

 def status(self) -> dict:
  return {
   "gate": "BOX",
   "allowed": self.allowed,
   "D": self.D,
   "D_cap": D_CAP,
   "C_crit": C_CRIT,
   "solver": SOLVER_NAME,
   "solver_declaration": (
    "2D-solver-backed projection (phi_fdtd-2D-TMz); 3D is V2 "
    "(MAP.md R9/O6)"),
   "receipt_hash": (self.receipt or {}).get("hash"),
   "receipt_input": (self.receipt or {}).get("input"),
  }


if __name__ == "__main__": # pragma: no cover
 d = issue_box_receipt()
 print(f"D-cap receipt: D={d['D']:.6f} <= {D_CAP:.6f} -> "
   f"EMIT {'ALLOWED' if d['allowed'] else 'REFUSED'}")
 print(f" solver: {d['solver']} ({d['solver_declaration']})")
 print(f" receipt seq={d['receipt']['seq']} input={d['receipt']['input']}")
 bad = decoherent_room_guard()
 print(f"decoherent room: D={bad['D']:.6f} -> "
   f"EMIT {'ALLOWED' if bad['allowed'] else 'REFUSED'}")
