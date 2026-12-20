# -*- coding: utf-8 -*-
"""
battery/_common.py — shared bootstrap for the PHI-BED battery stage (P4).

Provides:
  * the sys.path bootstrap (SIMS/ for the sims + _bootstrap + chapter_map +
    phibed_receipts + the sN modules; em-feild/ and XRF/ for the reused stack);
  * the corrected numeric anchors (RESEARCH.md §2) re-exported from the SIMS
    _bootstrap (C_CRIT is bound from engine.constants = 0.563263, NEVER
    phi_constants.C_CRIT = 0.618 — MAP.md R2);
  * the result-JSON writer (battery/results/) and the run_test harness.

Read-only w.r.t. PLAN.md / MAP.md / RESEARCH.md / SIMS/.  Nothing here mutates
the governing docs or the SIMS results.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import sys
import traceback
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BATTERY_DIR = Path(__file__).resolve().parent
CAMPAIGN_DIR = BATTERY_DIR.parent
SIMS_DIR = CAMPAIGN_DIR / "SIMS"
SIMS_RESULTS = SIMS_DIR / "results"
RESULTS_DIR = BATTERY_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# sys.path bootstrap (MAP.md §3 build prerequisite, R14)
# ---------------------------------------------------------------------------
_PHI_PHYSICS = Path(r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS")
# The campaign's OWN engine copy first (the campaign is self-contained);
# the estate's em-feild is the fallback when the copy is absent.
_EM_FEILD = CAMPAIGN_DIR / "em-feild"
if not _EM_FEILD.is_dir():
    _EM_FEILD = _PHI_PHYSICS / "em-feild"
# CAMPAIGN_DIR is on the path so the BUILT packages (``phibed.*``) are
# importable from the battery (the gate-4 closures import the shipped
# register guard — tranche-1 gate fix 1; the PT3/PT4/PT5 proving tests import
# the built ears/box/drive).  SIMS_DIR stays first so the sN_* modules and
# the SIMS ``chapter_map``/``phibed_receipts`` win over any same-named file.
for _p in (SIMS_DIR, CAMPAIGN_DIR, _EM_FEILD,
           _PHI_PHYSICS / "XRF"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from _bootstrap import (  # noqa: E402
    A, finalize, _NumpyEncoder,
    PHI, PHI_INV, PHI_SQ, PHI_SQ_INV, C_CRIT, C_EMERGENCE, GAMMA, C_TARGET,
    D_CAP,
    Q_CRIT, F_BASE, LADDER, LADDER_INVARIANT_HZ, EARTH_B_U_T,
    EXPOSURE_CAP_DEFAULT_U_T, EXPOSURE_CAP_SUPERVISED_U_T, DUTY_MAX,
    LSB_FS, GENE_PAIRS, CHAPTER_WEIGHTS_ROUNDED, GOLDEN_POINT_FRAC,
    MASTER_DURATION_MIN,
)
from chapter_map import compute_chapter_map, chapter_at, lane_at  # noqa: E402
import phibed_receipts as _pr  # noqa: E402

# The S1 sample is the declared wave part: a 10 s chapter-3 excerpt of the
# 60-min master (the full master is a declared derivation — SIMS README §4).
S1_WAV = SIMS_RESULTS / "s1_sample.wav"
S1_MANIFEST = SIMS_RESULTS / "s1_manifest.json"

# 16-bit PCM full-scale reference (the int16 tail; 1 LSB = 1/32767 FS).
FS = 32767.0


# ---------------------------------------------------------------------------
# Parameterized inputs (Task 0): --wav/--manifest from the CLI or the env
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class BatteryInputs:
    """The battery's WAV + manifest inputs, resolved once at import."""

    wav: Path
    manifest: Path


def resolve_inputs(argv: list[str] | None = None) -> BatteryInputs:
    """Resolve ``--wav``/``--manifest`` from the CLI or the environment.

    Priority: CLI ``--wav``/``--manifest`` > ``PHIBED_WAV``/``PHIBED_MANIFEST``
    > the SIMS sample defaults (so the early gates are unchanged).  The full
    60-min master is 1.38 GB / 3.456e8 frames; the windowed F1/F4 read only the
    declared chapter-3 windows, never the whole file.
    """
    argv = list(sys.argv[1:] if argv is None else argv)
    opts: dict[str, str] = {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--"):
            key = a[2:]
            if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
                opts[key] = argv[i + 1]
                i += 2
            else:
                opts[key] = ""
                i += 1
        else:
            i += 1
    wav = Path(opts.get("wav") or os.environ.get("PHIBED_WAV") or S1_WAV)
    manifest = Path(opts.get("manifest") or os.environ.get("PHIBED_MANIFEST")
                    or S1_MANIFEST)
    return BatteryInputs(wav=wav, manifest=manifest)


#: The resolved inputs, bound at import (``run_battery.py`` forwards these).
INPUTS = resolve_inputs()


# ---------------------------------------------------------------------------
# Chapter-3 window reader (Task 0): stream the declared windows, never the file
# ---------------------------------------------------------------------------
class Chapter3WindowReader:
    """Stream the declared chapter-3 windows from a WAV (never full-length).

    The manifest's chapter map + duty declare the chapter-3 structure: a
    100 ms drive burst + a 900 ms silence sub-window per 1 s cycle.  The
    reader seeks to each window and reads only that range, so the full
    60-min master (1.38 GB / 3.456e8 frames) is never loaded into RAM.
    """

    def __init__(self, wav_path: Path | None = None,
                 manifest_path: Path | None = None):
        self.wav_path = Path(wav_path) if wav_path else S1_WAV
        self.manifest_path = (Path(manifest_path) if manifest_path
                              else S1_MANIFEST)
        self.manifest: dict | None = None
        if self.manifest_path.exists():
            try:
                self.manifest = json.loads(
                    self.manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                self.manifest = None
        with wave.open(str(self.wav_path), "rb") as w:
            self.sr = int(w.getframerate())
            self.nchannels = int(w.getnchannels())
            self.sampwidth = int(w.getsampwidth())
            self.nframes = int(w.getnframes())
        if self.nchannels != 2 or self.sampwidth != 2:
            raise ValueError(
                f"{self.wav_path.name}: expected 16-bit stereo, got "
                f"{self.nchannels} ch / {self.sampwidth * 8}-bit")
        self.file_duration_s = self.nframes / self.sr
        (self.cycle_s, self.burst_s, self.t0, self.n_cycles,
         self.offset_s) = self._derive()

    def _derive(self) -> tuple[float, float, float, int, float]:
        """Derive (cycle_s, burst_s, t0, n_cycles, offset_s) from the map.

        ``offset_s`` is the MASTER time of file time 0: the chapter-3 excerpt
        starts at the ch3 offset, the full master at 0.  The chapter-3
        containment check uses ``offset_s + t0``.
        """
        man = self.manifest or {}
        cmap = man.get("chapter_map")
        if not cmap:
            cmap = compute_chapter_map()
        ch3 = cmap["chapters"][2]
        ch3_start = float(ch3["start_min"]) * 60.0
        ch3_end = float(ch3["end_min"]) * 60.0
        duty = man.get("duty") or {}
        cycle_s = float(duty.get("cycle_s", 1.0))
        burst_s = float(duty.get("burst_s", 0.10))
        offset_s = float(man.get("offset_s", ch3_start))
        # The file is the chapter-3 excerpt (shorter than the ch3 offset) or
        # the full master.  The excerpt's windows start at t=0 in file time.
        if self.file_duration_s < offset_s - 1.0:
            t0 = 0.0
            n = int(self.file_duration_s // cycle_s)
            return cycle_s, burst_s, t0, max(n, 0), offset_s
        t0 = offset_s
        n = int((ch3_end - offset_s) // cycle_s)
        return cycle_s, burst_s, t0, max(n, 0), 0.0

    def _f(self, s: float) -> int:
        return int(round(s * self.sr))

    def cycle_ranges(self) -> list[tuple[int, int]]:
        """One 1 s cycle per window (100 ms burst + 900 ms silence)."""
        return [(self._f(self.t0 + b * self.cycle_s),
                 self._f(self.t0 + (b + 1) * self.cycle_s))
                for b in range(self.n_cycles)]

    def drive_ranges(self) -> list[tuple[int, int]]:
        """The 100 ms drive bursts only."""
        return [(self._f(self.t0 + b * self.cycle_s),
                 self._f(self.t0 + b * self.cycle_s + self.burst_s))
                for b in range(self.n_cycles)]

    def silence_ranges(self) -> list[tuple[int, int]]:
        """The 900 ms silence sub-windows only."""
        return [(self._f(self.t0 + b * self.cycle_s + self.burst_s),
                 self._f(self.t0 + (b + 1) * self.cycle_s))
                for b in range(self.n_cycles)]

    def read_range(self, i0: int, i1: int) -> tuple[np.ndarray, np.ndarray]:
        """Read one frame range as (L, R) float arrays in FS units."""
        with wave.open(str(self.wav_path), "rb") as w:
            w.setpos(int(i0))
            raw = w.readframes(int(i1) - int(i0))
        d = np.frombuffer(raw, dtype=np.int16).reshape(
            -1, self.nchannels).astype(np.float64)
        return d[:, 0] / FS, d[:, 1] / FS

    def iter_ranges(self, ranges):
        """Yield (L, R) per range, opening the WAV once (streaming)."""
        with wave.open(str(self.wav_path), "rb") as w:
            for i0, i1 in ranges:
                w.setpos(int(i0))
                raw = w.readframes(int(i1) - int(i0))
                d = np.frombuffer(raw, dtype=np.int16).reshape(
                    -1, self.nchannels).astype(np.float64)
                yield d[:, 0] / FS, d[:, 1] / FS

    def read_first_cycle(self) -> tuple[np.ndarray, np.ndarray]:
        return self.read_range(*self.cycle_ranges()[0])

    def diagnostic_range(self) -> tuple[int, int]:
        """A fixed 10-cycle window for the forbidden-argmax diagnostic.

        The gate-5 confound (a bare argmax landing on the +-1 Hz duty-gate
        sideband) is measured over this fixed window at NFFT = 2**21 — the
        same resolution as the gate-5 battery.  It is a 10 s window, never
        the full-length file.
        """
        n = min(10, self.n_cycles)
        return (self._f(self.t0), self._f(self.t0 + n * self.cycle_s))


# ---------------------------------------------------------------------------
# Hash helpers (gate-4 hole (c): pcm_payload_sha256 vs file_sha256)
# ---------------------------------------------------------------------------
def file_sha256(path: Path) -> str:
    """SHA-256 of the WHOLE .wav file bytes (RIFF header + PCM payload)."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pcm_payload_sha256(path: Path) -> str:
    """SHA-256 of the WAV data chunk only (the PCM payload, no RIFF header)."""
    with wave.open(str(path), "rb") as w:
        raw = w.readframes(w.getnframes())
    return hashlib.sha256(raw).hexdigest()


def read_wav_pcm(path: Path) -> bytes:
    """The raw PCM payload bytes of a WAV file."""
    with wave.open(str(path), "rb") as w:
        return w.readframes(w.getnframes())


# ---------------------------------------------------------------------------
# Result writer + run harness
# ---------------------------------------------------------------------------
def write_result(test_id: str, data: dict) -> Path:
    path = RESULTS_DIR / f"{test_id}.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False, cls=_NumpyEncoder)
    return path


def run_test(test_id: str, title: str, fn):
    """Run one battery test, capture stdout/stderr, write results/<id>.json."""
    out, err = io.StringIO(), io.StringIO()
    data: dict = {}
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            data = fn()
    except Exception:
        err.write(traceback.format_exc())
        data = data or {}
        data.setdefault("assertions", [])
        data["assertions"].append(
            A("no_exception", "clean run", "exception raised", False))
    data = data or {}
    data.setdefault("id", test_id)
    data.setdefault("title", title)
    data.setdefault("assertions", [])
    data["stdout"] = out.getvalue()
    data["stderr"] = err.getvalue()
    finalize(data)
    write_result(test_id, data)
    verdict = "PASS" if data["pass"] else "FAIL"
    if not data["pass"]:
        # A spoken standing is stated by its kind, never as FAIL: when the
        # result declares its standing by kind — a top-level ``standing``
        # field naming a spoken kind, and/or ``kind`` tags on its
        # non-passing assertions — the console prints that kind as the
        # verdict word.  PASS and MATH WRONG are not spoken kinds here:
        # a true failure (MATH WRONG, the only kind stated as a failure)
        # keeps the FAIL word, as does any non-passing result that
        # declares no spoken kind.
        spoken_kinds = ("MISSING PIECE", "DATA REFUSAL",
                        "STALE EXPECTATION", "ENVIRONMENT", "WIRING")
        spoken = None
        standing = data.get("standing")
        if isinstance(standing, str):
            for kind in spoken_kinds:
                if kind in standing:
                    spoken = kind
                    break
        if spoken is None:
            for assertion in data.get("assertions", []):
                kind = assertion.get("kind")
                if (not assertion.get("pass") and isinstance(kind, str)
                        and kind and kind not in ("PASS", "MATH WRONG")):
                    spoken = kind
                    break
        if spoken is None and isinstance(standing, str):
            head = standing.split("—")[0].strip()
            if head and head not in ("PASS", "MATH WRONG"):
                spoken = head
        if spoken is not None:
            verdict = spoken
    print(f"[{test_id}] {verdict}  ({data['n_pass']}/{data['n_assertions']} assertions)  {title}")
    return data


def spoken_drop(row_id: str, reason: str, substitute: str) -> dict:
    """A QUIET row's spoken drop — never a silent pass (PLAN §3.2; task rule)."""
    return {
        "row": row_id,
        "status": "QUIET",
        "spoken_drop": reason,
        "wave_mode_substitute": substitute,
    }
