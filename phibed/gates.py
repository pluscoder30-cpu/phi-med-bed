# -*- coding: utf-8 -*-
"""
phibed/gates.py — the four phibed session gates (PT2; BUILD_PLAN Task 8).

Named LOCK / BOX / REGISTER / BIOCOUPLE — never ``G1..G4`` (MAP.md R10: the
XRF ``biochannel`` tissue gates keep their own G1..G4 names; the two
namespaces are distinct and never conflated).

 LOCK  the coordinate lock is earned: >= 2 stationary CSI reflectors and
   >= 3 anchor-class sources (the O7 counting; 05:116-118,126).
 BOX  the D-cap receipt holds: D <= 0.436737 over the person-sized voxel
   set before EMIT (3D-008; 05:134).
 REGISTER the DNA register is sourced and the three-stage display is live;
   no invented targets (R2; 05:143).
 BIOCOUPLE the eigenstate handshake is accepted: map packet upstream, donor
   packet accepted, floor-read inside the read window (05:135-137).

Every gate returns a :class:`GateResult`; ``check_all`` is the EMIT condition.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from phibed import C_CRIT, D_CAP, PHI_INV
from phibed.box.lock import BoxLock, LockSource, O7_RULE
from phibed.box.grid import SOLVER_NAME

#: The four session gates (the phibed namespace; never G1..G4).
GATE_NAMES = ("LOCK", "BOX", "REGISTER", "BIOCOUPLE")


@dataclass
class GateResult:
 """One gate's verdict: a name, a pass flag, and a spoken detail."""

 name: str
 passed: bool
 detail: dict = field(default_factory=dict)

 def as_dict(self) -> dict:
  return {"gate": self.name, "passed": self.passed,
    "detail": dict(self.detail)}


def check_lock(sources: list[LockSource] | None = None,
    n_csi: int = 3, n_uwb: int = 0, n_manual: int = 1) -> GateResult:
 """G1 LOCK: >= 2 stationary CSI reflectors and >= 3 anchor-class sources.

 ``sources`` (when given) is the explicit anchor list; otherwise the
 declared bedside default (3 CSI + 1 manual bearing) is counted.
 """
 if sources is None:
  sources = ([LockSource("csi", f"csi-{i}", stationary=True)
     for i in range(n_csi)]
     + [LockSource("uwb", f"uwb-{i}", stationary=True)
      for i in range(n_uwb)]
     + [LockSource("manual", f"manual-{i}", stationary=False)
      for i in range(n_manual)])
 lock = BoxLock()
 st = lock.update(sources)
 return GateResult(
  "LOCK", bool(st["box_claim"]),
  {"n_anchor_class_sources": st["n_anchor_class_sources"],
   "n_stationary_csi": st["n_stationary_csi"],
   "n_uwb": st["n_uwb"], "n_manual": st["n_manual"],
   "box_claim": st["box_claim"], "rule": O7_RULE})


def check_box(D: float) -> GateResult:
 """G2 BOX: D <= 0.436737 over the voxel set before EMIT (3D-008)."""
 return GateResult("BOX", float(D) <= D_CAP,
      {"D": float(D), "D_cap": D_CAP,
      "solver": SOLVER_NAME,
      "solver_declaration":
       "2D-solver-backed projection (phi_fdtd-2D-TMz); "
       "a 3D solver is V2 (MAP.md R9/O6)"})


def check_register(rows: list[dict] | None = None) -> GateResult:
 """G3 REGISTER: the DNA register is sourced; no invented targets (R2)."""
 if rows is None:
  from phibed.register.dna_register import build_sourced_register
  reg = build_sourced_register()
  rows = reg.rows
 sourced = bool(rows) and all(r.get("source") for r in rows)
 return GateResult("REGISTER", bool(sourced),
      {"n_rows": len(rows),
      "every_row_sourced": sourced,
      "refusal": None if sourced else
      "the register has no sourced rows (R2)"})


def check_biocouple(handshake_ok: bool, echo: dict | None = None) -> GateResult:
 """G4 BIOCOUPLE: the eigenstate handshake is accepted (05:135-137)."""
 detail = {"handshake_ok": bool(handshake_ok)}
 if echo is not None:
  detail["echo"] = echo
 detail["steps"] = ["map_packet", "donor_packet", "floor_read"]
 detail["floor_read_window"] = "silence"
 return GateResult("BIOCOUPLE", bool(handshake_ok), detail)


def check_all(gates: dict[str, bool]) -> dict:
 """The EMIT condition: every gate must hold; the unmet gates are named."""
 unmet = [g for g in GATE_NAMES if not gates.get(g)]
 return {"emit_allowed": not unmet, "unmet": unmet,
   "gates": {g: bool(gates.get(g)) for g in GATE_NAMES}}


def refused(name: str, reason: str, **detail) -> GateResult:
 """A refused gate (a spoken refusal, never a silent pass)."""
 return GateResult(name, False, {"reason": reason, **detail})


#: The C-ground (Law 171: the reboot floor is the phi-ground, never zero).
C_GROUND = PHI_INV
#: The emergence threshold (Law 183/195).
C_CRIT_ANCHOR = C_CRIT
