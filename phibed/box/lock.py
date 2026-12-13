# -*- coding: utf-8 -*-
"""
phibed/box/lock.py — the coordinate lock (PT4a; BUILD_PLAN Task 4).

The CSI / UWB / manual-bearing axis lock (05_WAVE_CLI_DEVICE.md:116-118,126;
PLAN.md PT4). The box claim issues only with >= 3 anchor-class sources and
>= 2 stationary CSI reflectors (the O7 counting: each stationary CSI reflector
= 1, each UWB ToF anchor = 1, a manual-confirm bearing = 1).

Lock loss -> hold-envelope + floors-continue (R7; 05:127). It is NEVER a hard
reset: the session holds the last envelope and the phi-ground floors continue
(Laws 171/2397).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

#: The O7 counting rule (RESEARCH.md §5 O7; 05:116-118,126).
O7_RULE = ("each stationary CSI reflector = 1, each UWB ToF anchor = 1, "
   "a manual-confirm bearing = 1; the box claim requires >= 3 total "
   "AND >= 2 stationary CSI reflectors")
MIN_ANCHOR_CLASS_SOURCES = 3
MIN_STATIONARY_CSI = 2


@dataclass
class LockSource:
 """One anchor-class source: a stationary CSI reflector, a UWB ToF anchor,
 or a manual-confirm bearing."""

 kind: str      # "csi" | "uwb" | "manual"
 source_id: str
 stationary: bool = True
 bearing_rad: Optional[float] = None
 tof_m: Optional[float] = None

 def __post_init__(self) -> None:
  if self.kind not in ("csi", "uwb", "manual"):
   raise ValueError(f"unknown lock source kind {self.kind!r}")


@dataclass
class BoxLock:
 """The axis lock + the box claim (the G1 gate's earned state)."""

 sources: list[LockSource] = field(default_factory=list)
 locked: bool = False
 box_claim: bool = False
 hold_envelope: bool = False
 floors_continue: bool = True
 n_anchor_class: int = 0
 n_stationary_csi: int = 0
 n_uwb: int = 0
 n_manual: int = 0

 def update(self, sources: list[LockSource]) -> dict:
  """Recompute the lock + box claim from the current anchor sources."""
  self.sources = list(sources)
  self.n_anchor_class = len(self.sources)
  self.n_stationary_csi = sum(
   1 for s in self.sources if s.kind == "csi" and s.stationary)
  self.n_uwb = sum(1 for s in self.sources if s.kind == "uwb")
  self.n_manual = sum(1 for s in self.sources if s.kind == "manual")
  # G1 LOCK: >= 2 stationary CSI reflectors (+ optional UWB ToF)
  self.locked = self.n_stationary_csi >= MIN_STATIONARY_CSI
  # the BOX claim: the lock AND >= 3 anchor-class sources (05:126)
  self.box_claim = bool(
   self.locked and self.n_anchor_class >= MIN_ANCHOR_CLASS_SOURCES)
  # a fresh lock clears the hold-envelope flag
  self.hold_envelope = False
  self.floors_continue = True
  return self.status()

 def lock_loss(self) -> dict:
  """Loss of >= 2 locks -> hold-envelope + floors-continue (R7).

  NEVER a hard reset: the state is held, the floors continue at the
  phi-ground (Law 171), and the box claim is withdrawn.
  """
  self.locked = False
  self.box_claim = False
  self.hold_envelope = True
  self.floors_continue = True
  return self.status()

 def status(self) -> dict:
  return {
   "locked": self.locked,
   "box_claim": self.box_claim,
   "hold_envelope": self.hold_envelope,
   "floors_continue": self.floors_continue,
   "n_anchor_class_sources": self.n_anchor_class,
   "n_stationary_csi": self.n_stationary_csi,
   "n_uwb": self.n_uwb,
   "n_manual": self.n_manual,
   "rule": O7_RULE,
  }


#: The O7 counting cases (the registered falsifier's table; S4 / RESEARCH O7).
O7_CASES = [
 (3, 0, 1, True, "3 CSI + 1 manual"),
 (2, 1, 0, True, "2 CSI + 1 UWB"),
 (1, 1, 1, False, "only 1 CSI reflector"),
 (2, 0, 0, False, "only 2 sources total"),
 (0, 3, 0, False, "no CSI reflector"),
]


def _sources(n_csi: int, n_uwb: int, n_manual: int) -> list[LockSource]:
 out = []
 for i in range(n_csi):
  out.append(LockSource("csi", f"csi-{i}", stationary=True))
 for i in range(n_uwb):
  out.append(LockSource("uwb", f"uwb-{i}", stationary=True))
 for i in range(n_manual):
  out.append(LockSource("manual", f"manual-{i}", stationary=False))
 return out
