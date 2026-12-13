# -*- coding: utf-8 -*-
"""
phibed/ears/wave_ear.py — the wave ear (PT3; 05 §4).

The actuator's own drive-integrity readback: the playback monitor reports
chapter / lane / frame against the manifest chapter map (05:115). It reads
``gen/PHI_ONE_MANIFEST.json`` (PT1's manifest) and never invents a position.
OPTIONAL: no manifest -> DROPPED with a spoken reason.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from .contract import EarReport, live, dropped

#: The built master manifest (PT1). phibed/ears/wave_ear.py -> campaign/gen/.
MANIFEST_PATH = Path(__file__).resolve().parents[2] / "gen" / "PHI_ONE_MANIFEST.json"
SR = 96000

#: The declared lane per chapter (05:87-91; the S11 readback grammar).
LANES = {
 1: "schumann_7.83Hz_standby_floor",
 2: "biocouple_handshake_carriers",
 3: "gene_pair_lanes + ladder_comb",
 4: "schumann_ladder_loops_12.67-963.07Hz",
 5: "composite_standdown_rung_descent",
}


class WaveEar:
 """The playback monitor readback (chapter / lane / frame)."""

 NAME = "wave"

 def __init__(self, manifest_path: Optional[Path] = None, sr: int = SR):
  self.manifest_path = (Path(manifest_path) if manifest_path
        else MANIFEST_PATH)
  self.sr = int(sr)
  self.manifest: Optional[dict] = None
  self.chapters: list[dict] = []
  self.golden_point_min: Optional[float] = None
  self._load()

 def _load(self) -> None:
  if not self.manifest_path.exists():
   return
  try:
   self.manifest = json.loads(
    self.manifest_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   self.manifest = None
   return
  cmap = self.manifest.get("chapter_map") or {}
  self.chapters = cmap.get("chapters") or []
  self.golden_point_min = cmap.get("golden_point_min")

 def chapter_at(self, t_min: float) -> Optional[int]:
  for ch in self.chapters:
   if ch["start_min"] <= t_min < ch["end_min"]:
    return int(ch["index"])
  if self.chapters:
   return int(self.chapters[-1]["index"])
  return None

 def lane_at(self, t_min: float) -> Optional[str]:
  ch = self.chapter_at(t_min)
  return LANES.get(ch) if ch is not None else None

 def readback(self, t_master_s: float) -> dict:
  t_min = t_master_s / 60.0
  ch = self.chapter_at(t_min)
  return {"t_master_s": t_master_s, "t_min": t_min, "chapter": ch,
    "lane": self.lane_at(t_min),
    "frame": int(round(t_master_s * self.sr))}

 def read(self, t_master_s: Optional[float] = None) -> EarReport:
  if self.manifest is None or not self.chapters:
   return dropped(
    self.NAME,
    f"no wave manifest at {self.manifest_path}; the wave ear is "
    "DROPPED, not invented (05:112-115)")
  if t_master_s is None:
   t_master_s = (self.golden_point_min or 0.0) * 60.0
  rb = self.readback(t_master_s)
  reason = (f"wave ear LIVE: ch{rb['chapter']} lane '{rb['lane']}' "
     f"frame {rb['frame']}")
  return live(self.NAME, reason, reading=rb)
