# -*- coding: utf-8 -*-
"""
phibed/ears/xrf_ear.py — the XRF ear (PT3; Laws 2396/2397/2398).

Imports ``engine/biochannel.py`` + ``engine/metals.py`` AS-IS (05 §4). The ear
runs the imported tissue channel and its OWN G1-G4 tissue gates
(``biochannel.py:84-124``) — the XRF gate namespace, never the phibed session
gates LOCK/BOX/REGISTER/BIOCOUPLE (MAP.md R10). OPTIONAL: absent -> DROPPED
with a spoken reason.

The tissue feed must carry its source per row; the imported channel refuses
feeds without one (the XRF discipline, R2).
"""
from __future__ import annotations

from typing import Optional

from engine import biochannel as _bio
from engine import metals as _metals

from .contract import EarReport, live, dropped


class XrfEar:
 """The tissue-channel coherence + elemental register (Laws 2396/2397/2398)."""

 NAME = "xrf"

 def __init__(self, tissue_feed: Optional[list] = None):
  self.feed = list(tissue_feed or [])

 def read(self) -> EarReport:
  if not self.feed:
   return dropped(
    self.NAME,
    "no tissue assay feed present; the xrf ear is optional and is "
    "DROPPED, not invented (05:112-115; Laws 171/2397)")
  try:
   rep = _bio.read_tissue_channel(self.feed)
  except ValueError as exc:
   # the imported channel refuses feeds without a source / with a
   # negative concentration (R2); the ear passes the refusal through
   # as a DROPPED report — it never invents a reading.
   return dropped(self.NAME, f"the tissue channel refused the feed: {exc}")
  gates = dict(rep.gates)
  g1 = bool(gates.get("G1_never_zero", False))
  g2 = bool(gates.get("G2_retention_above_crust", False))
  g3 = gates.get("G3_staircase", {})
  g4 = gates.get("G4_adjacent_class", {})
  g3_ok = "FAILED" not in str(g3.get("verdict", ""))
  g4_ok = "too few" not in str(g4.get("verdict", ""))
  all_ok = g1 and g2 and g3_ok and g4_ok
  # the metal registry rows for the tissue elements (metals.py AS-IS)
  metal_rows = []
  for row in rep.rows:
   try:
    m = _metals.metal(row["element"])
    metal_rows.append({"element": row["element"],
         "category": m.category,
         "coil_signature": m.has_coil_signature})
   except KeyError:
    metal_rows.append({"element": row["element"],
         "category": None,
         "coil_signature": None,
         "note": "not in the metal registry"})
  reading = {
   "tissue_report": {"rows": rep.rows, "gates": gates, "law": rep.law},
   "tissue_gates_pass": all_ok,
   "G1_never_zero": g1,
   "G2_retention_above_crust": g2,
   "G3_staircase": g3,
   "G4_adjacent_class": g4,
   "metal_registry": metal_rows,
   "gate_namespace": "XRF biochannel G1-G4 (not the phibed session gates)",
  }
  reason = (f"xrf ear LIVE: {len(rep.rows)} tissue rows, "
     f"G1-G4 {'PASS' if all_ok else 'FAIL'}")
  return live(self.NAME, reason, reading=reading)
