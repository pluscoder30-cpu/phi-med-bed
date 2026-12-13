# -*- coding: utf-8 -*-
"""battery/corporate/nanobot/ — the 40-test nanobot matrix (the plan §3).

``test_nanobot_40.py`` is the battery module (the eight group builders, the
real face probe, ``_validate_rows`` and ``run()``); ``nanobot_matrix.py`` is
the matrix harness that cross-runs the 40 tests over the 250 medical
batteries (Q2's 200 + Q3's 50) and writes the ONE committed artifact
``battery/results/nanobot_matrix.json``.  ``_matrix_conversions.md`` is the
claim map the guards point at.
"""
from __future__ import annotations

from . import test_nanobot_40

__all__ = ["test_nanobot_40"]
