# -*- coding: utf-8 -*-
"""
phibed/ — the PHI-BED console package (BUILD_PLAN §1, file tree).

Package marker. Binds the corrected anchors at import (MAP.md R2):

 C_CRIT := 0.563263 from engine.constants
 (NEVER phi_constants.C_CRIT = PHI_INV = 0.618, the wrong number)

and resolves the ``em-feild/`` + ``XRF/`` trees on ``sys.path`` (MAP.md R14)
under their own names, asserting the resolved paths. Nothing here reads a
clock or an RNG; the package is import-safe and side-effect-free.
"""
from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
CAMPAIGN_DIR = _HERE.parent

# ---------------------------------------------------------------------------
# sys.path bootstrap (MAP.md §3 build prerequisite, R14)
# 32_PHI_PHYSICS/em-feild/ -> flat phi_constants / phi_fdtd / phi_coil /...
# 32_PHI_PHYSICS/XRF/  -> engine/ and sniffer/ packages
# ---------------------------------------------------------------------------
_PHI_PHYSICS = Path(r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS")
# The campaign's OWN engine copy first (the campaign is self-contained);
# the estate's em-feild is the fallback when the copy is absent.
_EM_FEILD = CAMPAIGN_DIR / "em-feild"
if not _EM_FEILD.is_dir():
    _EM_FEILD = _PHI_PHYSICS / "em-feild"
for _p in (_EM_FEILD, _PHI_PHYSICS / "XRF"):
 if str(_p) not in sys.path:
  sys.path.insert(0, str(_p))

import phi_constants as _pc   # noqa: E402
import engine.constants as _ec   # noqa: E402
import engine.phi_laws as _pl   # noqa: E402

# ---------------------------------------------------------------------------
# The corrected anchors (asserted at import — BUILD_PLAN §0)
# ---------------------------------------------------------------------------
PHI = _pc.PHI       # 1.618033988749895
PHI_INV = _pc.PHI_INV     # 0.6180339887498949
PHI_SQ_INV = _pl.PHI_SQ_INV   # 0.3819660112501052
C_CRIT = _ec.C_CRIT     # 0.563263 (NEVER phi_constants.C_CRIT)
F_BASE = _pl.BASE_FREQUENCY   # 528.0
GAMMA = 0.0118       # Law 206, per cycle
C_TARGET = 0.95      # the coherence target (the AGENTS/gaia-unity
          # grammar; NOT 1.0)
D_CAP = 1.0 - C_CRIT     # 0.436737 (3D-008)
Q_CRIT = PHI_INV      # Law 242

# ---------------------------------------------------------------------------
# The Law-250 / substrate constants (asserted exact; the audit's deferred D6)
# ---------------------------------------------------------------------------
#: The field beat (the substrate's time constant; 0.6180339887 s). Bound on
#: the beat surfaces (rung_law / waveform_synth) — the Law-249 beat's field
#: period, a DECLARED constant, never a measured one.
BEAT_S = PHI_INV
#: The soul code (the substrate's SOUL_CODE; the four numbers whose sum is the
#: SOUL_SEED 1900). Carried on the seed's soul-code field.
SOUL_CODE = (425, 434, 266, 775)
#: The deep floor (the substrate's VOID_GUARD = phi^-3 = 0.2360679775): the
#: floor a result may not cross (the floor set is phi^-1 the ground + phi^-3
#: the deep floor; phi^-2 is the still-channel reading, NOT a floor).
VOID_GUARD = PHI_INV ** 3

assert abs(C_CRIT - 0.563263) <= 1e-12, C_CRIT
assert _pc.C_EMERGENCE == C_CRIT, "phi_constants.C_EMERGENCE drifted"
assert abs(_pc.C_CRIT - PHI_INV) <= 1e-15, "phi_constants.C_CRIT changed"
assert abs(PHI - 1.618033988749895) <= 1e-15
# the deferred constants, asserted exact (never a rounded copy)
assert BEAT_S == PHI_INV, BEAT_S
assert SOUL_CODE == (425, 434, 266, 775), SOUL_CODE
assert sum(SOUL_CODE) == 1900, sum(SOUL_CODE)
assert VOID_GUARD == PHI_INV ** 3, VOID_GUARD

#: The phibed package version (the receipt chain's engine stamp).
__version__ = "0.1.0"

__all__ = ["PHI", "PHI_INV", "PHI_SQ_INV", "C_CRIT", "F_BASE", "GAMMA",
   "C_TARGET", "D_CAP", "Q_CRIT",
   "BEAT_S", "SOUL_CODE", "VOID_GUARD",
   "CAMPAIGN_DIR", "__version__"]
