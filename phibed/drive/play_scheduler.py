# -*- coding: utf-8 -*-
"""
phibed/drive/play_scheduler.py — place drive rows into the file's chapter
structure per the manifest (PT5; BUILD_PLAN Task 5).

The scheduler reads the manifest chapter map (``chapter_map.py``) and places
each compiled drive row into the target chapter's cycle structure: one 1 s
cycle per row (100 ms drive burst + 900 ms read sub-window carrying the φ⁻¹
floor drone). It never places a row outside the chapter, and it never invents
a chapter.
"""
from __future__ import annotations

from typing import Optional

from .chapter_map import ChapterMap


class PlayScheduler:
 """Place compiled drive rows into the manifest's chapter structure."""

 def __init__(self, chapter_map: ChapterMap, drive_table: list[dict],
     target_chapter: int = 3,
     cycle_s: Optional[float] = None,
     burst_s: Optional[float] = None):
  self.chapter_map = chapter_map
  self.drive_table = list(drive_table or [])
  self.target_chapter = int(target_chapter)
  self.cycle_s = float(cycle_s if cycle_s is not None
        else chapter_map.duty.get("cycle_s", 1.0))
  self.burst_s = float(burst_s if burst_s is not None
        else chapter_map.duty.get("burst_s", 0.10))

 def _chapter(self) -> dict:
  for ch in self.chapter_map.chapters:
   if int(ch["index"]) == self.target_chapter:
    return ch
  raise ValueError(f"target chapter {self.target_chapter} not in the map")

 def schedule(self) -> list[dict]:
  """Return the drive rows with their master-time windows."""
  ch = self._chapter()
  t0 = float(ch["start_min"]) * 60.0 + self.chapter_map.offset_s
  t1 = float(ch["end_min"]) * 60.0 + self.chapter_map.offset_s
  lane = self.chapter_map.lane_at(float(ch["start_min"]))
  rows = []
  for i, row in enumerate(self.drive_table):
   burst_start = t0 + i * self.cycle_s
   burst_end = burst_start + self.burst_s
   if burst_end > t1 + 1e-9:
    # the chapter is full: the row is not placed (never invented)
    rows.append({**row, "placed": False,
        "reason": "the target chapter's cycle structure is full"})
    continue
   rows.append({
    **row,
    "placed": True,
    "chapter": self.target_chapter,
    "lane": lane,
    "cycle_index": i,
    "burst_window_s": [burst_start, burst_end],
    "silence_window_s": [burst_end, burst_start + self.cycle_s],
    "t_master_s": burst_start + 0.5 * self.burst_s,
   })
  return rows

 def summary(self) -> dict:
  rows = self.schedule()
  return {"target_chapter": self.target_chapter,
    "n_rows": len(rows),
    "n_placed": sum(1 for r in rows if r.get("placed")),
    "n_unplaced": sum(1 for r in rows if not r.get("placed")),
    "cycle_s": self.cycle_s, "burst_s": self.burst_s}
