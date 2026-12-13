# -*- coding: utf-8 -*-
"""
phibed/drive/chapter_map.py — the manifest chapter map parser/validator (PT5).

Parses ``gen/PHI_ONE_MANIFEST.json`` (PT1's chapter map) and validates the
chapter boundaries against the declared weights (05 §3: normalized φ⁻ᵏ,
ch1 = k4 … ch5 = k0; 6.1 / 9.9 / 16.0 / 25.9 / 42.0 %, sum 99.9 %). Also
exposes the chapter-3 read windows (the 100 ms drive burst + the 900 ms read
window per 1 s cycle; the read window carries the φ⁻¹ floor drone — the Z1/D3
fix, the field never rests at zero) the scheduler places drive rows into.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from phibed import PHI_INV

MANIFEST_PATH = Path(__file__).resolve().parents[2] / "gen" / "PHI_ONE_MANIFEST.json"

CHAPTER_K = [4, 3, 2, 1, 0]
CHAPTER_NAMES = [
 "ch1 rung-0 / standby",
 "ch2 biocouple ceremony",
 "ch3 micro band",
 "ch4 macro band",
 "ch5 release / return",
]
LANES = {
 1: "schumann_7.83Hz_standby_floor",
 2: "biocouple_handshake_carriers",
 3: "gene_pair_lanes + ladder_comb",
 4: "schumann_ladder_loops_12.67-963.07Hz",
 5: "composite_standdown_rung_descent",
}


def exact_weights() -> list[float]:
 raw = [PHI_INV ** k for k in CHAPTER_K]
 s = sum(raw)
 return [w / s for w in raw]


def compute_chapter_map(duration_min: float = 60.0) -> dict:
 """The full-precision chapter boundaries (the declared weights)."""
 w = exact_weights()
 bounds = [0.0]
 for wi in w:
  bounds.append(bounds[-1] + wi * duration_min)
 bounds[-1] = duration_min
 chapters = []
 for i, name in enumerate(CHAPTER_NAMES):
  chapters.append({
   "index": i + 1, "name": name, "k": CHAPTER_K[i],
   "weight_exact": w[i],
   "weight_percent_1dp": round(w[i] * 100.0, 1),
   "start_min": bounds[i], "end_min": bounds[i + 1],
  })
 return {"duration_min": duration_min, "weights_exact": w,
   "chapters": chapters,
   "golden_point_min": PHI_INV * duration_min}


class ChapterMap:
 """The parsed + validated manifest chapter map."""

 def __init__(self, manifest_path: Optional[Path] = None,
     duration_min: float = 60.0):
  self.manifest_path = (Path(manifest_path) if manifest_path
        else MANIFEST_PATH)
  self.manifest: Optional[dict] = None
  self.chapters: list[dict] = []
  self.duty: dict = {}
  self.offset_s: float = 0.0
  self._computed = compute_chapter_map(duration_min)
  self._load()

 def _load(self) -> None:
  if not self.manifest_path.exists():
   # no manifest: the computed map is the fallback (declared)
   self.chapters = self._computed["chapters"]
   self.duty = {"cycle_s": 1.0, "burst_s": 0.10, "fraction": 0.10}
   return
  try:
   self.manifest = json.loads(
    self.manifest_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   self.manifest = None
   self.chapters = self._computed["chapters"]
   self.duty = {"cycle_s": 1.0, "burst_s": 0.10, "fraction": 0.10}
   return
  cmap = self.manifest.get("chapter_map") or {}
  self.chapters = cmap.get("chapters") or self._computed["chapters"]
  self.duty = self.manifest.get("duty") or {
   "cycle_s": 1.0, "burst_s": 0.10, "fraction": 0.10}
  self.offset_s = float(self.manifest.get("offset_s", 0.0))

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

 def silence_windows(self, chapter_index: int = 3,
      cycle_s: Optional[float] = None,
      burst_s: Optional[float] = None) -> list[tuple[float, float]]:
  """The declared silence sub-windows of a chapter, in MASTER seconds.

  One 1 s cycle: a 100 ms drive burst + a 900 ms silence sub-window.
  """
  cycle = float(cycle_s if cycle_s is not None else self.duty.get("cycle_s", 1.0))
  burst = float(burst_s if burst_s is not None else self.duty.get("burst_s", 0.10))
  ch = self.chapters[chapter_index - 1]
  t0 = float(ch["start_min"]) * 60.0 + self.offset_s
  t1 = float(ch["end_min"]) * 60.0 + self.offset_s
  windows = []
  t = t0
  while t + cycle <= t1 + 1e-9:
   windows.append((t + burst, t + cycle))
   t += cycle
  return windows

 def validate(self) -> list[str]:
  """Validate the parsed manifest against the declared weights.

  Returns the list of violations (empty == the manifest is self-consistent).
  """
  v: list[str] = []
  if not self.chapters:
   return ["no chapters parsed"]
  comp = self._computed["chapters"]
  if len(self.chapters) != len(comp):
   v.append(f"chapter count {len(self.chapters)} != {len(comp)}")
  for got, exp in zip(self.chapters, comp):
   for key in ("index", "k"):
    if got.get(key) != exp[key]:
     v.append(f"ch{got.get('index')} {key}: {got.get(key)} != {exp[key]}")
   for key in ("start_min", "end_min"):
    if abs(float(got.get(key, 0.0)) - float(exp[key])) > 1e-6:
     v.append(f"ch{got.get('index')} {key}: {got.get(key)} != {exp[key]}")
  weights = [round(float(ch.get("weight_percent_1dp", 0.0)), 1)
     for ch in self.chapters]
  if weights != [6.1, 9.9, 16.0, 25.9, 42.0]:
   v.append(f"weights {weights} != [6.1, 9.9, 16.0, 25.9, 42.0]")
  return v
