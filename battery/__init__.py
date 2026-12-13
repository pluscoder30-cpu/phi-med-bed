# -*- coding: utf-8 -*-
"""battery/ — the PHI-BED falsifier battery (P4, extended in place).

Package marker so ``phibed.cli`` can lazily import ``battery.f_tests``
(BUILD_PLAN §1: the lazy import that breaks the PT2 <-> PT7b cycle).

The battery's modules import their siblings as top-level names
(``from _common import ...``), so the package adds its own directory to
``sys.path`` at import — a lazy ``import battery.f_tests`` from the campaign
root then resolves ``_common``/``corporate`` without the CWD being the battery
directory.
"""
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
