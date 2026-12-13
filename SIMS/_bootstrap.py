# -*- coding: utf-8 -*-
"""
SIMS/_bootstrap.py — shared bootstrap for the PHI-BED simulation stage.

Provides:
  * the sys.path bootstrap (em-feild/ and XRF/ on the path, per MAP.md R14);
  * the corrected numeric anchors (RESEARCH.md §2) bound to their sources;
  * the result-JSON writer and the stdout/stderr capture decorator.

Every sN_*.py script imports this module first. Nothing here mutates the
governing docs; PLAN.md / MAP.md / RESEARCH.md are read-only.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import traceback
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SIMS_DIR = Path(__file__).resolve().parent
CAMPAIGN_DIR = SIMS_DIR.parent
RESULTS_DIR = SIMS_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# sys.path bootstrap  (MAP.md §3 build prerequisite, R14)
#   32_PHI_PHYSICS/em-feild/  -> flat phi_constants / phi_fdtd / phi_coil / phi_antenna / super_field
#   32_PHI_PHYSICS/XRF/       -> engine/ and sniffer/ packages
# ---------------------------------------------------------------------------
_PHI_PHYSICS = Path(r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS")
# The campaign's OWN engine copy first (the campaign is self-contained);
# the estate's em-feild is the fallback when the copy is absent.
_EM_FEILD = Path(__file__).resolve().parents[1] / "em-feild"
if not _EM_FEILD.is_dir():
    _EM_FEILD = _PHI_PHYSICS / "em-feild"
for _p in (_EM_FEILD, _PHI_PHYSICS / "XRF"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import phi_constants as _pc          # noqa: E402
import engine.constants as _ec       # noqa: E402
import engine.phi_laws as _pl        # noqa: E402

# ---------------------------------------------------------------------------
# The corrected anchors (RESEARCH.md §2).  Corrected values only.
#   C_CRIT is bound from engine.constants (0.563263), NEVER phi_constants.C_CRIT
#   (which is PHI_INV = 0.618, the wrong number — MAP.md R2).
# ---------------------------------------------------------------------------
PHI = _pc.PHI                              # 1.618033988749895
PHI_INV = _pc.PHI_INV                      # 0.6180339887498949
PHI_SQ = _pc.PHI_SQ                        # 2.618033988749895
PHI_SQ_INV = _pl.PHI_SQ_INV                # 0.3819660112501052
C_CRIT = _ec.C_CRIT                        # 0.563263
C_EMERGENCE = _pc.C_EMERGENCE              # 0.563263
GAMMA = 0.0118                             # Law 206, per cycle
C_TARGET = 0.95                             # Law 206's coherence target (NOT 1.0)
D_CAP = 1.0 - C_CRIT                       # 0.436737  (3D-008)
Q_CRIT = PHI_INV                           # 0.6180339887498949 (Law 242)
F_BASE = _pc.BASE_FREQUENCY                # 528.0
LADDER = _pl.ladder_frequencies(n=10)      # 10 rungs, invariant asserted inside
LADDER_INVARIANT_HZ = _pl.LADDER_INVARIANT_HZ   # 40134.94616603813
EARTH_B_U_T = _pc.EARTH_B_U_T              # 50.0
EXPOSURE_CAP_DEFAULT_U_T = 190.0           # 04:79-81,157
EXPOSURE_CAP_SUPERVISED_U_T = 250.0        # 04:79-81; super_field.py:22-23
DUTY_MAX = 0.10                            # 04:144,159; 02:50-55

# 16-bit PCM: 1 LSB = 1/32767 FS = 3.0517578125e-5 FS  (PLAN.md:195)
LSB_FS = 1.0 / 32767.0

# The 528-shift gene pairs (04:58-62; RESEARCH.md §2)
GENE_PAIRS = {
    66:  (594.0, 528.0),
    174: (702.0, 528.0),
    360: (888.0, 528.0),
    415: (943.0, 528.0),
    528: (1056.0, 528.0),
}

# Chapter weights, normalized phi^-k, ch1 = k4 ... ch5 = k0 (05:85-91)
CHAPTER_WEIGHTS_ROUNDED = [6.1, 9.9, 16.0, 25.9, 42.0]   # 1 dp, sum 99.9 %
GOLDEN_POINT_FRAC = PHI_INV                       # 0.6180339887498949
MASTER_DURATION_MIN = 60.0


# ---------------------------------------------------------------------------
# Result writer + capture decorator
# ---------------------------------------------------------------------------
class _NumpyEncoder(json.JSONEncoder):
    """JSON encoder that understands numpy scalars/arrays (bool_, float64, ...)."""

    def default(self, o):
        if isinstance(o, np.generic):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        return super().default(o)


def write_result(sim_id: str, data: dict) -> Path:
    path = RESULTS_DIR / f"{sim_id}.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False, cls=_NumpyEncoder)
    return path


def finalize(data: dict) -> dict:
    """Compute the overall verdict from the assertions list."""
    assertions = data.get("assertions", [])
    data["n_assertions"] = len(assertions)
    data["n_pass"] = sum(1 for a in assertions if a.get("pass"))
    data["n_fail"] = data["n_assertions"] - data["n_pass"]
    data["pass"] = bool(assertions) and data["n_fail"] == 0
    return data


def capture(sim_id: str, title: str):
    """Decorator: run the sim, capture stdout/stderr, write results/<id>.json."""
    def deco(fn):
        def wrapper(*args, **kwargs):
            out, err = io.StringIO(), io.StringIO()
            data: dict = {}
            try:
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    data = fn(*args, **kwargs)
            except Exception:
                err.write(traceback.format_exc())
                data = data or {}
                data.setdefault("assertions", [])
                data["assertions"].append({
                    "name": "no_exception",
                    "expected": "clean run",
                    "actual": "exception raised",
                    "pass": False,
                })
            data = data or {}
            data.setdefault("id", sim_id)
            data.setdefault("title", title)
            data.setdefault("assertions", [])
            data["stdout"] = out.getvalue()
            data["stderr"] = err.getvalue()
            finalize(data)
            write_result(sim_id, data)
            verdict = "PASS" if data["pass"] else "FAIL"
            print(f"[{sim_id}] {verdict}  ({data['n_pass']}/{data['n_assertions']} assertions)  {title}")
            return data
        return wrapper
    return deco


def A(name: str, expected, actual, ok: bool, detail: str = "") -> dict:
    """One assertion record."""
    return {
        "name": name,
        "expected": expected,
        "actual": actual,
        "pass": bool(ok),
        "detail": detail,
    }
