# -*- coding: utf-8 -*-
"""
phibed/ears/contract.py — the DECLARED ear contract (PT3; BUILD_PLAN Task 3).

Every ear reports LIVE or DROPPED with a SPOKEN reason; no ear invents a
reading (05_WAVE_CLI_DEVICE.md:112-115; PLAN.md PT3; RESEARCH.md §1 PT3).
The contract is the grammar every ear module implements; PT2 imports it later
(MAP.md §5 note 2).

The grammar is falsifiable:
 * ``status`` is exactly ``LIVE`` or ``DROPPED``;
 * the ``reason`` is non-empty (a drop is never silent — Laws 171/2397);
 * a ``DROPPED`` ear carries NO reading (an absent sensor never fabricates
 one);
 * a ``LIVE`` ear carries a reading (a live claim with nothing behind it is a
 silent absence).

``check_contract`` returns the list of violations (empty == the report is
legal); it accepts an ``EarReport`` or a plain dict so a serialized drop
record can be re-checked.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

LIVE = "LIVE"
DROPPED = "DROPPED"
STATUSES = (LIVE, DROPPED)


@dataclass
class EarReport:
 """One ear's report: LIVE or DROPPED, a spoken reason, and (LIVE only) a reading."""

 ear: str
 status: str
 reason: str
 reading: Optional[Any] = None
 meta: dict = field(default_factory=dict)

 def __post_init__(self) -> None:
  if self.status not in STATUSES:
   raise ValueError(
    f"ear status must be LIVE or DROPPED, got {self.status!r}")
  if not isinstance(self.reason, str) or not self.reason.strip():
   raise ValueError("an ear report must carry a spoken reason")
  if self.status == DROPPED and self.reading is not None:
   raise ValueError(
    f"{self.ear}: a DROPPED ear must not carry a reading "
    "(no ear invents a reading)")
  if self.status == LIVE and self.reading is None:
   raise ValueError(
    f"{self.ear}: a LIVE ear must carry a reading "
    "(a live claim with nothing behind it is a silent absence)")

 @property
 def live(self) -> bool:
  return self.status == LIVE

 @property
 def dropped(self) -> bool:
  return self.status == DROPPED

 def as_dict(self) -> dict:
  return {"ear": self.ear, "status": self.status, "reason": self.reason,
    "reading": self.reading, "meta": dict(self.meta)}


def live(ear: str, reason: str, reading: Any = None, **meta) -> EarReport:
 """A LIVE report; ``reading`` is required (a live claim needs a reading)."""
 return EarReport(ear=ear, status=LIVE, reason=reason, reading=reading,
      meta=meta)


def dropped(ear: str, reason: str, **meta) -> EarReport:
 """A DROPPED report; the reading is always None (absent is spoken)."""
 return EarReport(ear=ear, status=DROPPED, reason=reason, reading=None,
      meta=meta)


def check_contract(report) -> list[str]:
 """Return the list of contract violations (empty == the report is legal)."""
 if isinstance(report, EarReport):
  ear = report.ear
  status = report.status
  reason = report.reason
  reading = report.reading
 elif isinstance(report, dict):
  ear = report.get("ear", "<unnamed>")
  status = report.get("status")
  reason = report.get("reason")
  reading = report.get("reading")
 else:
  return [f"report is not an EarReport or dict: {type(report).__name__}"]
 violations: list[str] = []
 if status not in STATUSES:
  violations.append(f"{ear}: status {status!r} is not LIVE or DROPPED")
 if not isinstance(reason, str) or not reason.strip():
  violations.append(f"{ear}: no spoken reason")
 if status == DROPPED and reading is not None:
  violations.append(f"{ear}: a DROPPED ear carries a reading (invented)")
 if status == LIVE and reading is None:
  violations.append(f"{ear}: a LIVE ear carries no reading")
 return violations
