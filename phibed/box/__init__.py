# -*- coding: utf-8 -*-
"""phibed/box/ — the software box: the coordinate lock + the voxel D-cap grid.

PT4a (BUILD_PLAN Task 4): ``lock.py`` earns the axis lock / box claim;
``grid.py`` is the phi_fdtd-2D-TMz voxel D-cap projection. PT4b (Task 6) adds
the sealed D-cap receipt.
"""
from .lock import (
 LockSource, BoxLock, O7_RULE, O7_CASES,
 MIN_ANCHOR_CLASS_SOURCES, MIN_STATIONARY_CSI,
)
from .grid import (
 VoxelGrid, SOLVER_NAME, D_CAP_CATEGORY_MAPPING, ZERO_FORCING_V2,
 LAW_2900_DEVIATION,
)
from .receipt import (
 BoxReceipt, compute_d_cap, build_receipt, issue_box_receipt,
 verify_box_receipt, decoherent_room_guard, DEFAULT_WAV,
 DECOHERENT_C_VACUUM, DECOHERENT_D_EXPECTED,
)

__all__ = [
 "LockSource", "BoxLock", "O7_RULE", "O7_CASES",
 "MIN_ANCHOR_CLASS_SOURCES", "MIN_STATIONARY_CSI",
 "VoxelGrid", "SOLVER_NAME", "D_CAP_CATEGORY_MAPPING", "ZERO_FORCING_V2",
 "LAW_2900_DEVIATION",
 "BoxReceipt", "compute_d_cap", "build_receipt", "issue_box_receipt",
 "verify_box_receipt", "decoherent_room_guard", "DEFAULT_WAV",
 "DECOHERENT_C_VACUUM", "DECOHERENT_D_EXPECTED",
]
