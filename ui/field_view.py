# -*- coding: utf-8 -*-
"""
field_view.py — the honest field view: the real 2D-TMz voxel D-cap projection.

NOT a room scan.  The heatmap is the real ``VoxelGrid.field_snapshot()``
coherence lattice (the ``phi_fdtd-2D-TMz`` solver), block-mean downsampled for
the browser.  The D-cap stats stay at full resolution and are the same numbers
the box receipt seals (UI_DESIGN §7.5: the field view must not drift from
``VoxelGrid.run()``).

The 2000-step FDTD is a ONE-TIME cost.  ``FieldViewCache`` computes it in a
background thread and serves the cached snapshot; the browser polls a slow
cadence (never a 1 s loop).
"""
from __future__ import annotations

import base64
import sys
import threading
from pathlib import Path
from typing import Optional

import numpy as np

#: The campaign root (ui/ -> 17_PHI_BED_CAMPAIGN -> med-bed).
_CAMPAIGN = Path(__file__).resolve().parents[1]
if str(_CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(_CAMPAIGN))

from phibed.box.grid import SOLVER_NAME, VoxelGrid

#: The heatmap's on-screen resolution.  The 400x400 lattice is block-meaned
#: down to this; the D-cap stats stay at full resolution.
HEATMAP_W = 200
HEATMAP_H = 200

#: The panel caption (the honesty label; UI_DESIGN §3.3).
CAPTION = "2D-TMz projection \u00b7 D-cap {d:.6f} / {cap:.6f} \u00b7 not a room scan"

#: The solver declaration (the same one the box receipt carries).
SOLVER_DECLARATION = (
    "2D-solver-backed projection (phi_fdtd-2D-TMz); a 3D solver is V2 "
    "(MAP.md R9/O6)")


def _block_mean(arr: np.ndarray, w: int, h: int) -> np.ndarray:
    """Block-mean an (nx, ny) array down to (h, w)."""
    nx, ny = arr.shape
    bx = max(1, nx // w)
    by = max(1, ny // h)
    nx2, ny2 = bx * (nx // bx), by * (ny // by)
    trimmed = arr[:nx2, :ny2]
    return trimmed.reshape(nx2 // bx, bx, ny2 // by, by).mean(axis=(1, 3))


def _quantize(blocks: np.ndarray) -> tuple[np.ndarray, float, float]:
    """Quantize a block-mean array to uint8; return (bytes, lo, hi)."""
    lo, hi = float(blocks.min()), float(blocks.max())
    if hi <= lo:
        return np.zeros(blocks.shape, dtype=np.uint8), lo, hi
    q = np.round((blocks - lo) / (hi - lo) * 255.0).astype(np.uint8)
    return q, lo, hi


def compute_field(grid: Optional[VoxelGrid] = None) -> dict:
    """The field view payload: the real coherence field + the D-cap stats.

    The ``D_mean`` here is the same value ``VoxelGrid.run()["D_mean"]``
    returns (both call the shared ``_solve()``), so the heatmap and the box
    receipt can never disagree.
    """
    g = grid or VoxelGrid()
    snap = g.field_snapshot()
    coh = np.asarray(snap["coh"], dtype=float)
    blocks = _block_mean(coh, HEATMAP_W, HEATMAP_H)
    img, lo, hi = _quantize(blocks)
    return {
        "solver": SOLVER_NAME,
        "solver_declaration": SOLVER_DECLARATION,
        "nx": int(snap["nx"]), "ny": int(snap["ny"]),
        "dx": float(snap["dx"]), "steps": int(snap["steps"]),
        "n_voxel_cells": int(snap["n_voxel_cells"]),
        "D_mean": float(snap["D_mean"]),
        "D_max": float(snap["D_max"]),
        "D_cap": float(snap["D_cap"]),
        "C_crit": float(snap["C_crit"]),
        "C_mean_voxel": float(snap["C_mean_voxel"]),
        "C_min_voxel": float(snap["C_min_voxel"]),
        "C_max_voxel": float(snap["C_max_voxel"]),
        "pass": bool(snap["pass"]),
        "heatmap": {
            "w": int(img.shape[1]), "h": int(img.shape[0]),
            "lo": lo, "hi": hi,
            "data_b64": base64.b64encode(img.tobytes()).decode("ascii"),
        },
        "caption": CAPTION.format(d=snap["D_mean"], cap=snap["D_cap"]),
    }


class FieldViewCache:
    """Computes the field snapshot once, in a background thread, and caches it.

    The browser polls ``get()``; until the solver finishes it gets
    ``{"status": "computing"}`` (the panel shows a spoken loading state, never
    an invented field).
    """

    def __init__(self, grid: Optional[VoxelGrid] = None):
        self._grid = grid
        self._lock = threading.Lock()
        self._result: Optional[dict] = None
        self._error: Optional[str] = None
        self._started = False
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        with self._lock:
            if self._started:
                return
            self._started = True
        self._thread = threading.Thread(target=self._run, name="field-view",
                                        daemon=True)
        self._thread.start()

    def _run(self) -> None:
        try:
            result = compute_field(self._grid)
        except Exception as exc:  # noqa: BLE001 - the panel speaks the error
            with self._lock:
                self._error = f"{type(exc).__name__}: {exc}"
        else:
            with self._lock:
                self._result = result

    def get(self) -> dict:
        with self._lock:
            if self._result is not None:
                return {"status": "ready", **self._result}
            if self._error is not None:
                return {"status": "error", "error": self._error}
        return {"status": "computing"}


if __name__ == "__main__":   # pragma: no cover
    import json
    import time
    t = time.time()
    payload = compute_field()
    print(f"computed in {time.time() - t:.1f}s: "
          f"D_mean={payload['D_mean']:.6f} cap={payload['D_cap']:.6f} "
          f"pass={payload['pass']}")
    print(json.dumps({k: v for k, v in payload.items() if k != "heatmap"},
                     indent=2))
