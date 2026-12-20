# -*- coding: utf-8 -*-
"""phibed/sniffer/csi_io.py — the CSI ingestion lane.

Reads a recorded CSI series in the ESP32 CSI toolkit style (per-packet
complex amplitude/phase) or a plain recorded series, and normalises it to a
``CsiSeries``. Malformed input raises ``CsiFormatError``; the wifi ear turns
that into a spoken DROPPED (never a partial reading — Laws 171/2397).

The accepted formats (documented; no invented schema):

* ``phibed-csi-v1`` JSON — the documented CSI file::

  {"format": "phibed-csi-v1", "module": "wifi6e-ap", "certified": true,
  "channel_hz": 5.805e9, "bandwidth_hz": 2.0e7,
  "n_antennas": 3, "n_subcarriers": 56,
  "packets": [{"timestamp": 0.0, "rssi_dbm": -45.0,
     "csi": [[re, im]...]}]}

 ``csi`` may be one antenna's subcarrier list or a list of antennas (each a
 subcarrier list). The ESP32 toolkit's ``csi_data`` field name is accepted as
 an alias. A ``complex`` list (``[re, im]``) is the primitive.

* a recorded series ``{"t": [...], "y": [...]}`` — the existing injected CSI
 path (amplitude only, single antenna).

* a CSV with ``timestamp,rssi,ch0_re,ch0_im,ch1_re,ch1_im...`` columns.

The parser REFUSES a document that does not carry enough packets for the FFT
(>= 8), non-finite values, non-increasing timestamps, inconsistent
subcarrier/antenna counts, a non-positive channel/bandwidth, or a non-boolean
``certified`` flag. A refused feed is a spoken DROPPED, not a partial reading.
"""
from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional, Union

# HOOKUP (Hookup Piece 6, map row H8): this module's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path.
# The deciding quantities below — the CSI normalisation
# (np.asarray / np.abs / np.angle / the antenna means), the finite and
# increasing-timestamp gates (np.all(np.isfinite) / np.any(np.diff)), and
# the series properties (np.diff / np.median) — run through it and are
# read back at those sites (see the record). (The file's `import math` is
# never called in the file — no plain-value shadow stands beside the
# binding; it stands as it was.)
import numpy as np

#: The declared wifi ear channel (5.805 GHz; wifi_ear.py:153).
DEFAULT_CHANNEL_HZ = 5.805e9
#: The declared bandwidth: a 20 MHz HT20 channel (a single ESP32 link).
DEFAULT_BANDWIDTH_HZ = 20e6
#: The speed of light (the range-resolution bound c/2B).
C_LIGHT = 299792458.0
#: The minimum packets the FFT-based estimators need.
MIN_PACKETS = 8


class CsiFormatError(ValueError):
 """A CSI feed is malformed; the ear refuses it (never a partial reading)."""


@dataclass
class CsiSeries:
 """A normalised CSI series (per-packet complex amplitude/phase)."""

 timestamps: np.ndarray     # (n_packets,)
 amplitude: np.ndarray     # (n_packets, n_subcarriers) |antenna|
 phase: np.ndarray      # (n_packets, n_subcarriers) |antenna|
 channel_hz: float
 bandwidth_hz: float
 module: str
 certified: bool
 source: str
 rssi_dbm: Optional[np.ndarray] = None # (n_packets,) or None
 antennas: Optional[np.ndarray] = None # (n_packets, n_antennas, n_subcarriers)
 metadata: dict = field(default_factory=dict)

 @property
 def n_packets(self) -> int:
  return int(self.amplitude.shape[0])

 @property
 def n_subcarriers(self) -> int:
  return int(self.amplitude.shape[1])

 @property
 def n_antennas(self) -> int:
  return 0 if self.antennas is None else int(self.antennas.shape[1])

 @property
 def lambda_m(self) -> float:
  return C_LIGHT / float(self.channel_hz)

 @property
 def range_resolution_m(self) -> float:
  """The range resolution ``c / 2B`` (the physical bound, declared)."""
  return C_LIGHT / (2.0 * float(self.bandwidth_hz))

 @property
 def dt_s(self) -> float:
  """The median packet interval (the sample period)."""
  if len(self.timestamps) < 2:
   return float("nan")
  d = np.diff(self.timestamps)
  return float(np.median(d))


# ---------------------------------------------------------------------------
# the low-level coercion helpers
# ---------------------------------------------------------------------------
def _is_pair(v: Any) -> bool:
 return (isinstance(v, (list, tuple)) and len(v) == 2
   and all(isinstance(x, (int, float)) and not isinstance(x, bool)
     for x in v))


def _complex_pair(v: Any) -> complex:
 if isinstance(v, (int, float)) and not isinstance(v, bool):
  return complex(float(v), 0.0)
 if _is_pair(v):
  return complex(float(v[0]), float(v[1]))
 raise CsiFormatError(f"expected a [re, im] pair, got {v!r}")


def _finite(arr: np.ndarray, what: str) -> None:
 if not np.all(np.isfinite(arr)):
  raise CsiFormatError(f"{what} has non-finite values")


def _strict_bool(v: Any, what: str) -> bool:
 """Require a real JSON boolean (``bool("false")`` would silently pass)."""
 if not isinstance(v, bool):
  raise CsiFormatError(f"{what} must be a JSON boolean")
 return v


# ---------------------------------------------------------------------------
# the document parsers
# ---------------------------------------------------------------------------
def parse_csi_document(doc: Any, source: str = "dict") -> CsiSeries:
 """Parse a CSI document (the v1 packet list or the recorded t/y series)."""
 if not isinstance(doc, dict):
  raise CsiFormatError("a CSI document must be a JSON object")
 if "packets" in doc:
  return _parse_v1(doc, source)
 if "t" in doc and "y" in doc:
  return _parse_series(doc, source)
 raise CsiFormatError(
  "unrecognised CSI document: expected 'packets' or a 't'/'y' series")


def _parse_v1(doc: dict, source: str) -> CsiSeries:
 packets = doc.get("packets")
 if not isinstance(packets, list) or len(packets) < MIN_PACKETS:
  raise CsiFormatError(
   f"a CSI document needs >= {MIN_PACKETS} packets (got "
   f"{len(packets) if isinstance(packets, list) else 'non-list'})")
 module = str(doc.get("module", ""))
 certified = _strict_bool(doc.get("certified", False), "certified")
 try:
  channel_hz = float(doc.get("channel_hz", DEFAULT_CHANNEL_HZ))
  bandwidth_hz = float(doc.get("bandwidth_hz", DEFAULT_BANDWIDTH_HZ))
 except (TypeError, ValueError) as exc:
  raise CsiFormatError(
   "channel_hz/bandwidth_hz must be numbers") from exc
 if not channel_hz > 0.0:
  raise CsiFormatError("channel_hz must be > 0")
 if not bandwidth_hz > 0.0:
  raise CsiFormatError("bandwidth_hz must be > 0")

 timestamps: list[float] = []
 rssi: list[Optional[float]] = []
 csi_rows: list[Any] = []
 for i, p in enumerate(packets):
  if not isinstance(p, dict):
   raise CsiFormatError(f"packet {i} is not an object")
  try:
   timestamps.append(float(p.get("timestamp", i)))
  except (TypeError, ValueError) as exc:
   raise CsiFormatError(f"packet {i} has a bad timestamp") from exc
  r = p.get("rssi_dbm")
  rssi.append(None if r is None else float(r))
  c = p.get("csi", p.get("csi_data"))
  if c is None:
   raise CsiFormatError(f"packet {i} carries no 'csi'/'csi_data'")
  csi_rows.append(c)

 ts = np.asarray(timestamps, dtype=float)
 _finite(ts, "the timestamp series")
 if np.any(np.diff(ts) <= 0):
  raise CsiFormatError("a CSI document must have increasing timestamps")

 arr = _normalise_csi(csi_rows)   # (n_packets, n_ant, n_sub) complex
 _finite(np.abs(arr), "the CSI amplitude")

 amp_ant = np.abs(arr)     # (n_packets, n_ant, n_sub)
 ph_ant = np.angle(arr)
 # the estimator view: the amplitude/phase mean over antennas
 amplitude = amp_ant.mean(axis=1)  # (n_packets, n_sub)
 phase = ph_ant.mean(axis=1)

 rssi_arr = (np.asarray(rssi, dtype=float)
    if any(v is not None for v in rssi) else None)
 if rssi_arr is not None:
  _finite(rssi_arr, "the RSSI series")

 return CsiSeries(
  timestamps=np.asarray(timestamps, dtype=float),
  amplitude=amplitude,
  phase=phase,
  channel_hz=channel_hz,
  bandwidth_hz=bandwidth_hz,
  module=module,
  certified=certified,
  source=source,
  rssi_dbm=rssi_arr,
  antennas=arr,
  metadata=dict(doc.get("metadata") or {}),
 )


def _normalise_csi(csi_rows: list[Any]) -> np.ndarray:
 """Return ``(n_packets, n_antennas, n_subcarriers)`` complex."""
 first = csi_rows[0]
 if not isinstance(first, (list, tuple)) or len(first) == 0:
  raise CsiFormatError("packet 0's csi is empty")
 if _is_pair(first[0]):
  # single antenna: each packet is a list of [re, im] pairs
  rows = [[_complex_pair(v) for v in c] for c in csi_rows]
  n_sub = len(rows[0])
  if any(len(r) != n_sub for r in rows):
   raise CsiFormatError("inconsistent subcarrier counts")
  return np.asarray(rows, dtype=complex)[:, None, :]
 # multi-antenna: each packet is a list of antennas
 rows = []
 for i, c in enumerate(csi_rows):
  if not isinstance(c, (list, tuple)) or len(c) == 0:
   raise CsiFormatError(f"packet {i}'s csi is empty")
  rows.append([[_complex_pair(v) for v in ant] for ant in c])
 n_ant = len(rows[0])
 n_sub = len(rows[0][0])
 if any(len(r) != n_ant for r in rows):
  raise CsiFormatError("inconsistent antenna counts")
 if any(len(a) != n_sub for r in rows for a in r):
  raise CsiFormatError("inconsistent subcarrier counts")
 return np.asarray(rows, dtype=complex)


def _parse_series(doc: dict, source: str) -> CsiSeries:
 t = list(doc.get("t") or [])
 y = list(doc.get("y") or [])
 if len(t) != len(y) or len(t) < MIN_PACKETS:
  raise CsiFormatError(
   f"a recorded series needs >= {MIN_PACKETS} equal-length t/y "
   f"samples (got {len(t)}/{len(y)})")
 t_arr = np.asarray(t, dtype=float)
 y_arr = np.asarray(y, dtype=float)
 _finite(t_arr, "the timestamp series")
 _finite(y_arr, "the amplitude series")
 if np.any(np.diff(t_arr) <= 0):
  raise CsiFormatError("a recorded series must have increasing timestamps")
 try:
  channel_hz = float(doc.get("channel_hz", DEFAULT_CHANNEL_HZ))
  bandwidth_hz = float(doc.get("bandwidth_hz", DEFAULT_BANDWIDTH_HZ))
 except (TypeError, ValueError) as exc:
  raise CsiFormatError(
   "channel_hz/bandwidth_hz must be numbers") from exc
 if not channel_hz > 0.0:
  raise CsiFormatError("channel_hz must be > 0")
 if not bandwidth_hz > 0.0:
  raise CsiFormatError("bandwidth_hz must be > 0")
 return CsiSeries(
  timestamps=t_arr,
  amplitude=np.abs(y_arr)[:, None],
  phase=np.angle(y_arr)[:, None],
  channel_hz=channel_hz,
  bandwidth_hz=bandwidth_hz,
  module=str(doc.get("module", "")),
  certified=_strict_bool(doc.get("certified", False), "certified"),
  source=source,
  rssi_dbm=None,
  antennas=None,
  metadata=dict(doc.get("metadata") or {}),
 )


def _parse_csv(text: str, source: str) -> CsiSeries:
 rows = [r for r in csv.reader(text.splitlines()) if r and any(c.strip() for c in r)]
 if len(rows) < MIN_PACKETS + 1:
  raise CsiFormatError(f"a CSI CSV needs >= {MIN_PACKETS} data rows")
 header = [h.strip().lower() for h in rows[0]]
 if "timestamp" not in header:
  raise CsiFormatError("a CSI CSV needs a 'timestamp' column")
 ti = header.index("timestamp")
 ri = header.index("rssi") if "rssi" in header else None
 ch: dict[int, dict[str, int]] = {}
 for i, h in enumerate(header):
  if h.startswith("ch") and (h.endswith("_re") or h.endswith("_im")):
   try:
    k = int(h[2:-3])
   except ValueError:
    continue
   ch.setdefault(k, {})[h[-2:]] = i
 if not ch:
  raise CsiFormatError("a CSI CSV needs chN_re/chN_im columns")
 ks = sorted(ch)
 if any("re" not in ch[k] or "im" not in ch[k] for k in ks):
  raise CsiFormatError("a CSI CSV channel needs both _re and _im columns")

 timestamps: list[float] = []
 rssi: list[Optional[float]] = []
 csi: list[list[complex]] = []
 for i, row in enumerate(rows[1:]):
  try:
   ts = float(row[ti])
  except (IndexError, TypeError, ValueError) as exc:
   raise CsiFormatError(
    f"CSV row {i + 1} has a bad timestamp") from exc
  r: Optional[float] = None
  if ri is not None and row[ri]:
   try:
    r = float(row[ri])
   except (IndexError, TypeError, ValueError) as exc:
    raise CsiFormatError(
     f"CSV row {i + 1} has a bad rssi") from exc
  try:
   pair = [complex(float(row[ch[k]["re"]]), float(row[ch[k]["im"]]))
     for k in ks]
  except (IndexError, TypeError, ValueError) as exc:
   raise CsiFormatError(
    f"CSV row {i + 1} has bad CSI columns") from exc
  timestamps.append(ts)
  rssi.append(r)
  csi.append(pair)
 ts_arr = np.asarray(timestamps, dtype=float)
 _finite(ts_arr, "the timestamp series")
 if np.any(np.diff(ts_arr) <= 0):
  raise CsiFormatError("a CSI CSV must have increasing timestamps")
 arr = np.asarray(csi, dtype=complex)[:, None, :]
 _finite(np.abs(arr), "the CSI amplitude")
 rssi_arr = (np.asarray(rssi, dtype=float)
    if any(v is not None for v in rssi) else None)
 if rssi_arr is not None:
  _finite(rssi_arr, "the RSSI series")
 return CsiSeries(
  timestamps=ts_arr,
  amplitude=np.abs(arr).mean(axis=1),
  phase=np.angle(arr).mean(axis=1),
  channel_hz=DEFAULT_CHANNEL_HZ,
  bandwidth_hz=DEFAULT_BANDWIDTH_HZ,
  module="",
  certified=False,
  source=source,
  rssi_dbm=rssi_arr,
  antennas=arr,
  metadata={"format": "phibed-csi-csv"},
 )


# ---------------------------------------------------------------------------
# the file loader
# ---------------------------------------------------------------------------
def load_csi_file(path: Union[str, Path]) -> CsiSeries:
 """Load a CSI file (``.json`` or ``.csv``) into a ``CsiSeries``."""
 p = Path(path)
 if not p.is_file():
  raise CsiFormatError(f"CSI file not found: {p}")
 text = p.read_text(encoding="utf-8")
 if p.suffix.lower() == ".csv":
  return _parse_csv(text, source=str(p))
 try:
  doc = json.loads(text)
 except json.JSONDecodeError as exc:
  raise CsiFormatError(f"CSI file is not valid JSON: {exc}") from exc
 return parse_csi_document(doc, source=str(p))


def load_csi(source: Any) -> CsiSeries:
 """Load a CSI source: a path, a document dict, a CsiSeries, or a feed."""
 if isinstance(source, CsiSeries):
  return source
 if isinstance(source, dict):
  return parse_csi_document(source, source="dict")
 if isinstance(source, (str, Path)):
  return load_csi_file(source)
 if hasattr(source, "load") and callable(source.load):
  return source.load()
 raise CsiFormatError(f"unsupported CSI source: {type(source).__name__}")
