# -*- coding: utf-8 -*-
"""phibed/sniffer/feed.py — the CSI feed (a file re-read on every load).

A ``CsiFeed`` is the live-ingestion primitive: it points at a CSI file (or a
baseline file) and re-reads it on every ``load``. The UI's 4-5 s poll
therefore follows a recorded series that is being appended to, without a
background watcher thread (the console stays single-writer; MAP.md R1/R12).

A feed is OPTIONAL. Absent -> the wifi ear is DROPPED with a spoken reason
(05:112-115; Laws 171/2397). A malformed feed -> DROPPED with the parse error
spoken, never a partial reading.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Optional, Union

from .csi_io import CsiFormatError, CsiSeries, load_csi


class CsiFeed:
 """A CSI file/feed: re-read on every ``load`` (a live series)."""

 def __init__(self, source: Union[str, Path, dict, CsiSeries],
     baseline_source: Optional[Union[str, Path, dict, CsiSeries]] = None,
     label: Optional[str] = None):
  self.source = source
  self.baseline_source = baseline_source
  self.label = label or (str(source) if isinstance(source, (str, Path))
        else "csi-feed")

 def load(self) -> CsiSeries:
  """Load the current series (re-reads the file every call)."""
  return load_csi(self.source)

 def load_baseline(self) -> Optional[CsiSeries]:
  """Load the empty-room baseline, if one is configured."""
  if self.baseline_source is None:
   return None
  return load_csi(self.baseline_source)

 def describe(self) -> dict:
  return {"label": self.label, "source": str(self.source),
    "baseline": (None if self.baseline_source is None
        else str(self.baseline_source))}


def feed_from_env(env: Optional[dict] = None) -> Optional[CsiFeed]:
 """Build a ``CsiFeed`` from ``PHIBED_CSI_FILE`` (+ ``PHIBED_CSI_BASELINE``).

 Returns ``None`` when no CSI file is configured — the honest default (the
 wifi ear stays DROPPED).
 """
 import os
 env = os.environ if env is None else env
 path = env.get("PHIBED_CSI_FILE")
 if not path:
  return None
 return CsiFeed(path, baseline_source=env.get("PHIBED_CSI_BASELINE"),
     label=path)
