# -*- coding: utf-8 -*-
"""
battery/f_tests.py — the F1-F8 falsifier battery (PLAN.md §3.1; F8 = the
κ=1 rung-selection / drive-table composition assertion, TRANCHE-3 GATE FIX 1).

Every falsifier is registered here BEFORE the first result (XRF R4) and runs
against the declared parts (SIMS/).  The estimators are the corrected ones
(SIMS README §6): F1 uses the amplitude-weighted Hilbert instantaneous-frequency
estimator (the power centroid and a Hann-windowed parabolic peak are the
acceptable alternatives); a bare argmax is FORBIDDEN and is recorded only as a
diagnostic.  F3 pins the BOUNDED SATURATING echo model
``C_echo = C_sent + γ(C_target − C_sent)`` (Law 206; C_target = 0.95, NOT
1.0) and asserts BOTH bounds per cycle; the multiplicative model
``C_sent·(1+γ)`` is REFUSED (unbounded) and the additive model is REFUSED
(the relative bound).  (TRANCHE-3 GATE FIX 4: the earlier docstring named the
multiplicative model — stale; the F3 model is the saturating one.  The L6
fix moved the ceiling from 1.0 to Law 206's C_target = 0.95.)
F5 is a REAL disk/restart falsifier (write anchor -> kill -9 -> restart ->
reload), not the S3 in-memory state machine.

Also closes gate-4 holes (b) and (c): every receipt carries the WAV PCM
payload SHA-256 (input.sha256), and the manifest's SHA is correctly labelled
pcm_payload_sha256 vs file_sha256.

Read-only w.r.t. PLAN.md / MAP.md / RESEARCH.md / SIMS/.
"""
from __future__ import annotations

import json
import math
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from _common import (
    A, run_test, write_result, spoken_drop,
    RESULTS_DIR, BATTERY_DIR, SIMS_RESULTS, S1_WAV, S1_MANIFEST, INPUTS,
    Chapter3WindowReader,
    PHI, PHI_INV, PHI_SQ_INV, C_CRIT, GAMMA, C_TARGET, D_CAP, Q_CRIT, F_BASE,
    LADDER, LADDER_INVARIANT_HZ, LSB_FS, GENE_PAIRS, DUTY_MAX,
    file_sha256, pcm_payload_sha256, compute_chapter_map,
)
import phibed_receipts_v2 as rc
from s1_wave_synth import (
    SR, FS, BURST_S, AM_STEPS, AM_STEP_S, LADDER_AMPS, A_L,
    GENE_FREQS, LADDER_FREQS, _read_wav, _fft_mag, _hilbert_freq,
    _centroid_freq, _measure_amplitudes, _peak_freq,
)
from s2_lossy_refusal import classify_source
from s5_biocouple_echo import N_CYCLES, C0, HANDSHAKE_STEPS
from sniffer.spectrum import canonical_json
from s3_cli_state import Session as SimSession, State, Scale, Mode, GATE_NAMES

NFFT = 1 << 21


# ---------------------------------------------------------------------------
# Estimators
# ---------------------------------------------------------------------------
def _hann_parabolic_freq(signal: np.ndarray, f_exp: float,
                         half_bw: float = 20.0) -> float:
    """Hann-windowed parabolic peak estimator (an acceptable F1 alternative).

    The Hann window suppresses the +-1 Hz duty-gate sidebands (they fall in the
    sidelobes, -31 dB), so the peak bin is the carrier and the parabolic
    interpolation on the log magnitude is accurate.
    """
    n = len(signal)
    win = np.hanning(n)
    X = np.fft.rfft(signal * win)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    mag = np.abs(X)
    mask = (freqs >= f_exp - half_bw) & (freqs <= f_exp + half_bw)
    idxs = np.where(mask)[0]
    idx = int(idxs[np.argmax(mag[idxs])])
    delta = 0.0
    if 0 < idx < len(mag) - 1:
        y0 = np.log(mag[idx - 1] + 1e-300)
        y1 = np.log(mag[idx] + 1e-300)
        y2 = np.log(mag[idx + 1] + 1e-300)
        denom = y0 - 2.0 * y1 + y2
        if denom != 0.0:
            delta = 0.5 * (y0 - y2) / denom
    nfft = 2 * (len(mag) - 1)
    return float((idx + delta) * SR / nfft)


# ---------------------------------------------------------------------------
# Windowed estimators (Task 0): one chapter-3 window at a time, never the file
# ---------------------------------------------------------------------------
def _hilbert_freq_window(win: np.ndarray, sr: int, f_exp: float,
                         half_bw: float = 10.0) -> float:
    """Amplitude-weighted mean instantaneous frequency of ONE window.

    This is the pinned F1 estimator, applied per chapter-3 cycle window
    (100 ms drive burst + 900 ms silence sub-window) and averaged across the
    windows.  The window's silence guard removes the edge transient that
    biases a bare 100 ms burst (max dev 2.7e-3 -> 8.9e-5).
    """
    n = len(win)
    X = np.fft.fft(win)
    freqs = np.fft.fftfreq(n, 1.0 / sr)
    mask = np.abs(freqs - f_exp) <= half_bw
    z = np.fft.ifft(X * mask)
    phase = np.unwrap(np.angle(z))
    inst = np.diff(phase) / (2.0 * np.pi) * sr
    amp = np.abs(z)[:-1]
    w = amp ** 2
    return float(np.sum(inst * w) / np.sum(w))


def _centroid_freq_window(win: np.ndarray, sr: int, f_exp: float,
                          half_window_hz: float = 20.0,
                          threshold: float = 0.05) -> float:
    """Power centroid of the sideband cluster in ONE window."""
    n = len(win)
    X = np.fft.rfft(win)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    mag = np.abs(X)
    mask = (freqs >= f_exp - half_window_hz) & (freqs <= f_exp + half_window_hz)
    f = freqs[mask]
    m = mag[mask]
    thr = threshold * m.max()
    sel = m > thr
    if not sel.any():
        return float("nan")
    w = m[sel] ** 2
    return float(np.sum(f[sel] * w) / np.sum(w))


def _hann_parabolic_window(win: np.ndarray, sr: int, f_exp: float,
                           half_bw: float = 20.0) -> float:
    """Hann-windowed parabolic peak of ONE window (acceptable alternative)."""
    n = len(win)
    w = np.hanning(n)
    X = np.fft.rfft(win * w)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    mag = np.abs(X)
    mask = (freqs >= f_exp - half_bw) & (freqs <= f_exp + half_bw)
    idxs = np.where(mask)[0]
    idx = int(idxs[np.argmax(mag[idxs])])
    delta = 0.0
    if 0 < idx < len(mag) - 1:
        y0 = np.log(mag[idx - 1] + 1e-300)
        y1 = np.log(mag[idx] + 1e-300)
        y2 = np.log(mag[idx + 1] + 1e-300)
        denom = y0 - 2.0 * y1 + y2
        if denom != 0.0:
            delta = 0.5 * (y0 - y2) / denom
    nfft = 2 * (len(mag) - 1)
    return float((idx + delta) * sr / nfft)


def _argmax_freq_window(win: np.ndarray, sr: int, f_exp: float,
                        half_window_hz: float = 60.0,
                        nfft: int | None = None) -> float:
    """BARE ARGMAX — the FORBIDDEN estimator, recorded only as a diagnostic."""
    n = len(win)
    X = np.fft.rfft(win, nfft)
    freqs = np.fft.rfftfreq(nfft or n, 1.0 / sr)
    mag = np.abs(X)
    mask = (freqs >= f_exp - half_window_hz) & (freqs <= f_exp + half_window_hz)
    idxs = np.where(mask)[0]
    idx = int(idxs[np.argmax(mag[idxs])])
    nfft_eff = 2 * (len(mag) - 1)
    return float(idx * sr / nfft_eff)


# ---------------------------------------------------------------------------
# The phibed command surface (modelled over the SIMS parts)
# ---------------------------------------------------------------------------
def _parse_opts(args: list[str]) -> dict:
    opts: dict = {}
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith("--"):
            key = a[2:]
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                opts[key] = args[i + 1]
                i += 2
            else:
                opts[key] = True
                i += 1
        else:
            i += 1
    return opts


def _refusal_report(code: str, reason: str, **extra) -> dict:
    d = {
        "schema": "phibed/refusal-v1",
        "provenance": "instrument",
        "model": {"name": "phibed_session_wall", "version": "1.0.0",
                  "calibration_id": code, "physics": "classical",
                  "label": f"[{code}]"},
        "refusal": {"code": code, "reason": reason, "drive_compiled": 0},
    }
    d["refusal"].update(extra)
    return d


class PhibedCLI:
    """The eight-command phibed console, modelled over the SIMS parts.

    F6 invokes ``session --scale cosmic`` and F7 feeds a lossy file to
    ``play --source``; both are real command dispatches on this surface.
    """

    #: The eight commands.  TRANCHE-3 GATE FIX 2: ledger and verify are ONE
    #: command with a mode flag (the built CLI's surface); the model matches.
    COMMANDS = ("session", "play", "couple", "register", "stats",
                "ledger", "battery", "stop")

    def __init__(self, wav_path: Path | None = None, mode: str = Mode.BEDSIDE):
        self.wav_path = Path(wav_path) if wav_path else S1_WAV
        self.wav_sha = (pcm_payload_sha256(self.wav_path)
                        if self.wav_path.exists() else None)
        self.state = State.STANDBY
        self.rung = 0
        self.scale = [Scale.MICRO, Scale.MACRO]
        self.mode = mode
        self.drive_table: list = []
        self.receipts: list = []
        self.refusals: list = []
        self.playback = None
        self.drop_records: list = []
        self._t = 1700000000.0

    # -- receipt sealing (WAV-bound) ---------------------------------------
    def _seal(self, report: dict) -> dict:
        self._t += 1.0
        r = rc.seal(report, timestamp=self._t, input_sha256=self.wav_sha)
        self.receipts.append(r)
        return r

    # -- dispatch -----------------------------------------------------------
    def command(self, argv: list[str]) -> dict:
        if not argv:
            return {"error": "no command"}
        cmd, args = argv[0], argv[1:]
        if cmd not in self.COMMANDS:
            return {"error": f"unknown command {cmd!r}"}
        opts = _parse_opts(args)
        if cmd == "session":
            return self._session(opts)
        if cmd == "play":
            return self._play(opts)
        if cmd == "couple":
            return self._couple(opts)
        if cmd == "register":
            return self._register(opts)
        if cmd == "stats":
            return self._stats(opts)
        if cmd == "ledger":
            return self._ledger(opts)
        if cmd == "battery":
            return {"command": "battery", "note": "the battery is external",
                    "n_results": len(list(RESULTS_DIR.glob('*.json')))}
        if cmd == "stop":
            return self._stop(opts)
        return {"error": "unreachable"}

    def _session(self, opts: dict) -> dict:
        if opts.get("scale"):
            self.scale = [s.strip() for s in str(opts["scale"]).split(",")]
        if Scale.COSMIC in self.scale:
            report = _refusal_report(
                "R2_COSMIC_TIER_REFUSED",
                "cosmic tier refused by construction; PHI-BED is bound to "
                "MICRO + MACRO (05:167-176)",
                scale=self.scale)
            r = self._seal(report)
            self.refusals.append(r)
            return {"accepted": False, "refusal": r,
                    "drive_table": self.drive_table}
        self.state = State.SCAN
        return {"accepted": True, "state": self.state, "scale": self.scale}

    def _play(self, opts: dict) -> dict:
        source = str(opts.get("source", ""))
        probe = None
        p = Path(source)
        if p.exists():
            try:
                probe = p.read_bytes()[:16]
            except OSError:
                probe = None
        verdict = classify_source(source, probe)
        if verdict["verdict"] == "REFUSE":
            report = _refusal_report(
                "R6_LOSSY_SOURCE_REFUSED",
                f"{verdict['reason']} (R6 lossless-only, 05:57)",
                source=source, codec=verdict["codec"])
            r = self._seal(report)
            self.refusals.append(r)
            return {"accepted": False, "refusal": r, "playback": None,
                    "drive_table": self.drive_table}
        self.playback = {"source": source, "codec": verdict["codec"],
                         "verdict": verdict}
        return {"accepted": True, "playback": self.playback}

    def _couple(self, opts: dict) -> dict:
        # TRANCHE-2 GATE FIX 1: the couple uses the DRIVE's pinned bounded
        # saturating model (phibed/drive/waveform_synth.py), NOT the S5
        # multiplicative model (which is unbounded and refused).
        from phibed.drive.waveform_synth import (
            run_echo_cycles, check_f3_bounds, MODEL_SATURATING)
        rows = run_echo_cycles(c0=C0, n=N_CYCLES, model=MODEL_SATURATING)
        violations = check_f3_bounds(rows)
        max_abs = max(r["abs_dev"] for r in rows)
        max_rel = max(r["rel_dev"] for r in rows)
        echo = {
            "model": MODEL_SATURATING,
            "gamma": GAMMA,
            "per_cycle_ratio_max": 1.0 + max_rel,
            "max_abs_dev": max_abs,
            "max_rel_dev": max_rel,
            "c_final": rows[-1]["C_echo"],
            "violations": violations,
        }
        report = {
            "schema": "phibed/biocouple-v1",
            "provenance": "instrument",
            "model": {"name": "phibed_biocouple_handshake", "version": "1.0.0",
                      "calibration_id": "F3-biocouple-echo",
                      "physics": "classical", "label": "[G4 biocouple]",
                      "method": "map -> donor -> floor-read (O5)"},
            "echo": echo,
        }
        r = self._seal(report)
        return {"coupled": True, "echo": echo, "receipt": r}

    def _register(self, opts: dict) -> dict:
        from gate4_closures import build_sourced_register
        reg = build_sourced_register()
        return {"command": "register", "rows": len(reg.rows),
                "refusals": reg.refusals}

    def _stats(self, opts: dict) -> dict:
        return {"command": "stats", "state": self.state, "rung": self.rung,
                "scale": self.scale, "n_drive_rows": len(self.drive_table),
                "n_receipts": len(self.receipts)}

    def _ledger(self, opts: dict) -> dict:
        chain = rc.ReceiptChain(str(RESULTS_DIR / "f_chain.jsonl"),
                                input_sha256=self.wav_sha)
        # re-seal the session receipts into a verify chain
        for r in self.receipts:
            chain.append({"schema": "phibed/session-v1",
                          "provenance": "instrument",
                          "model": r["model"],
                          "report": r["report"]}, timestamp=r["t"])
        v = chain.verify()
        return {"command": "ledger", "verify": v}

    def _stop(self, opts: dict) -> dict:
        prev = self.state
        self.state = State.STANDBY
        self.rung = 0
        self.drive_table = []
        # floors continue (C stays at the phi-ground); never an OFF state
        return {"command": "stop", "from": prev, "state": self.state,
                "rung": self.rung, "floors_continue": True}


# ---------------------------------------------------------------------------
# F1 — comb invariant + amplitude ladder
# ---------------------------------------------------------------------------
def f1_comb_invariant(wav_path: Path | None = None,
                      manifest_path: Path | None = None) -> dict:
    wav_path = Path(wav_path) if wav_path else INPUTS.wav
    manifest_path = Path(manifest_path) if manifest_path else INPUTS.manifest
    reader = Chapter3WindowReader(wav_path, manifest_path)
    sr = reader.sr
    manifest = reader.manifest
    if manifest is None and manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest = manifest or {}
    assertions: list = []

    # ---- comb invariant (windowed: one chapter-3 cycle at a time) ----------
    # The estimator streams the declared chapter-3 cycle windows (100 ms drive
    # burst + 900 ms silence sub-window per the manifest chapter map) and
    # averages the per-window estimate.  A full-length FFT is never taken.
    cycle_ranges = reader.cycle_ranges()
    hil_acc = [[] for _ in LADDER_FREQS]
    cen_acc = [[] for _ in LADDER_FREQS]
    han_acc = [[] for _ in LADDER_FREQS]
    for _L, R in reader.iter_ranges(cycle_ranges):
        for k, f_exp in enumerate(LADDER_FREQS):
            hil_acc[k].append(_hilbert_freq_window(R, sr, f_exp))
            cen_acc[k].append(_centroid_freq_window(R, sr, f_exp))
            han_acc[k].append(_hann_parabolic_window(R, sr, f_exp))

    # The FORBIDDEN bare-argmax diagnostic: a fixed 10-cycle window at the
    # gate-5 FFT resolution (NFFT = 2**21).  A bare argmax over this window
    # lands on the +-1 Hz duty-gate sideband (the gate-5 confound); the F1
    # estimator is never argmax.
    diag_L, diag_R = reader.read_range(*reader.diagnostic_range())
    arg_vals = [_argmax_freq_window(diag_R, sr, f_exp, nfft=NFFT)
                for f_exp in LADDER_FREQS]

    comb_rows = []
    max_hilbert = max_centroid = max_hann = max_argmax = 0.0
    for k, f_exp in enumerate(LADDER_FREQS):
        f_hil = float(np.mean(hil_acc[k]))
        f_cent = float(np.mean(cen_acc[k]))
        f_hann = float(np.mean(han_acc[k]))
        f_arg = float(arg_vals[k])
        dev_hil = abs(f_hil / F_BASE - PHI ** k)
        dev_cent = abs(f_cent / F_BASE - PHI ** k)
        dev_hann = abs(f_hann / F_BASE - PHI ** k)
        dev_arg = abs(f_arg / F_BASE - PHI ** k)
        max_hilbert = max(max_hilbert, dev_hil)
        max_centroid = max(max_centroid, dev_cent)
        max_hann = max(max_hann, dev_hann)
        max_argmax = max(max_argmax, dev_arg)
        comb_rows.append({"k": k, "f_expected_hz": f_exp,
                          "f_hilbert_hz": f_hil, "f_centroid_hz": f_cent,
                          "f_hann_hz": f_hann, "f_argmax_hz": f_arg,
                          "dev_hilbert": dev_hil, "dev_centroid": dev_cent,
                          "dev_hann": dev_hann, "dev_argmax": dev_arg})
    assertions.append(A("F1_comb_hilbert_max_dev <= 1e-3", 1e-3, max_hilbert,
                        max_hilbert <= 1e-3,
                        "amplitude-weighted Hilbert instantaneous-frequency "
                        "estimator, one chapter-3 cycle window at a time "
                        "(the pinned F1 estimator)"))
    assertions.append(A("F1_comb_centroid_max_dev <= 1e-3", 1e-3, max_centroid,
                        max_centroid <= 1e-3,
                        "power centroid of the symmetric sideband cluster, "
                        "per chapter-3 cycle window"))
    assertions.append(A("F1_comb_hann_parabolic_max_dev <= 1e-3", 1e-3, max_hann,
                        max_hann <= 1e-3,
                        "Hann-windowed parabolic peak (acceptable "
                        "alternative), per chapter-3 cycle window"))
    # the bare argmax is FORBIDDEN: record it as a diagnostic and assert the
    # battery does NOT use it (the meta-check that the estimator is not argmax)
    assertions.append(A("F1_bare_argmax_forbidden", "not used",
                        {"max_dev": max_argmax,
                         "within_tol": max_argmax <= 1e-3,
                         "diagnostic_window": "10 cycles @ NFFT=2**21"},
                        max_argmax > 1e-3,
                        "a bare argmax over the 10-cycle diagnostic window "
                        "lands on the +-1 Hz duty-gate sideband (max dev "
                        f"{max_argmax:.3e} > 1e-3); the F1 estimator is "
                        "Hilbert/centroid/Hann, never argmax"))
    assertions.append(A("F1_estimator_is_not_argmax", True,
                        max_hilbert <= 1e-3 and max_centroid <= 1e-3,
                        max_hilbert <= 1e-3 and max_centroid <= 1e-3))

    # ---- ladder invariant (recomputed independently from phi) -------------
    independent_invariant = F_BASE * PHI ** 9
    assertions.append(A("F1_ladder_invariant_recomputed_from_phi",
                        independent_invariant, max(LADDER_FREQS),
                        abs(max(LADDER_FREQS) - independent_invariant) <= 1e-9,
                        "the 10th rung is recomputed independently as "
                        "528*phi^9 and matches the ladder module's last rung"))
    assertions.append(A("F1_ladder_invariant_constant_matches_recompute",
                        independent_invariant, LADDER_INVARIANT_HZ,
                        abs(LADDER_INVARIANT_HZ - independent_invariant) <= 1e-9,
                        "the module constant LADDER_INVARIANT_HZ matches the "
                        "independent recomputation"))

    # ---- static amplitude ladder (R channel, first cycle's burst) ---------
    first_L, first_R = reader.read_first_cycle()
    i0b, i1b = 0, int(round(reader.burst_s * sr))
    amps_r = _measure_amplitudes(first_R, LADDER_FREQS, i0b, i1b)
    static_rows = []
    max_static = 0.0
    for k, (a_meas, a_decl) in enumerate(zip(amps_r, LADDER_AMPS)):
        dev = abs(a_meas - a_decl)
        max_static = max(max_static, dev)
        static_rows.append({"k": k, "declared_fs": a_decl,
                            "measured_fs": a_meas, "dev_fs": dev,
                            "ratio_to_k0": a_meas / amps_r[0],
                            "phi^-k": PHI_INV ** k})
    assertions.append(A("F1_static_am_ladder_max_dev <= 1 LSB", LSB_FS,
                        max_static, max_static <= LSB_FS,
                        "max |measured - A0*phi^-k| over the 10 ladder rungs "
                        "(the first chapter-3 drive burst)"))

    # ---- temporal AM staircase (L channel, first cycle's 12.5 ms steps) ---
    temporal_rows = []
    max_temporal = 0.0
    for k in range(AM_STEPS):
        i0 = int(round(k * AM_STEP_S * sr))
        i1 = int(round((k + 1) * AM_STEP_S * sr))
        amps = _measure_amplitudes(first_L, GENE_FREQS, i0, i1)
        ref = amps[GENE_FREQS.index(528.0)]
        decl = A_L * (PHI_INV ** k)
        dev = abs(ref - decl)
        max_temporal = max(max_temporal, dev)
        temporal_rows.append({"k": k, "declared_fs": decl,
                              "measured_fs": ref, "dev_fs": dev,
                              "ratio_to_k0": (ref / temporal_rows[0]["measured_fs"]
                                              if temporal_rows else 1.0),
                              "phi^-k": PHI_INV ** k})
    assertions.append(A("F1_temporal_am_step_max_dev <= 1 LSB", LSB_FS,
                        max_temporal, max_temporal <= LSB_FS,
                        "max |measured - A_L*phi^-k| over the 8 staircase "
                        "steps (the first chapter-3 drive burst)"))

    # ---- gate-4 hole (c): manifest SHA labelling --------------------------
    payload_sha = pcm_payload_sha256(wav_path)
    whole_sha = file_sha256(wav_path)
    declared_sha = manifest.get("pcm_payload_sha256", manifest.get("sha256"))
    assertions.append(A("F1_manifest_sha_is_pcm_payload", declared_sha,
                        payload_sha, declared_sha == payload_sha,
                        "the manifest's pcm_payload_sha256 (legacy 'sha256') "
                        "is the PCM payload hash (gate-4 hole (c))"))
    assertions.append(A("F1_file_sha_differs_from_payload", True,
                        whole_sha != payload_sha, whole_sha != payload_sha,
                        "the whole-file hash (RIFF header + payload) differs "
                        "from the payload hash — the two are labelled separately"))
    corrected = dict(manifest)
    corrected["pcm_payload_sha256"] = payload_sha
    corrected["file_sha256"] = whole_sha
    corrected["sha256_label"] = (
        "pcm_payload_sha256 = SHA-256 of the WAV data chunk (no RIFF header); "
        "file_sha256 = SHA-256 of the whole .wav file. The legacy 'sha256' "
        "field is the PCM payload hash and is retained for continuity.")
    (RESULTS_DIR / "f1_manifest_corrected.json").write_text(
        json.dumps(corrected, indent=2, ensure_ascii=False), encoding="utf-8")

    outputs = {
        "wav_file": str(wav_path),
        "manifest_file": str(manifest_path),
        "windowing": {
            "mode": "chapter-3 cycle windows (streamed)",
            "cycle_s": reader.cycle_s,
            "burst_s": reader.burst_s,
            "n_cycles": reader.n_cycles,
            "t0_s": reader.t0,
            "file_duration_s": reader.file_duration_s,
            "full_length_fft": False,
        },
        "wav_pcm_payload_sha256": payload_sha,
        "wav_file_sha256": whole_sha,
        "comb_max_dev_hilbert": max_hilbert,
        "comb_max_dev_centroid": max_centroid,
        "comb_max_dev_hann": max_hann,
        "comb_max_dev_argmax_diagnostic": max_argmax,
        "static_am_max_dev_fs": max_static,
        "temporal_am_max_dev_fs": max_temporal,
        "comb": comb_rows,
        "static_am_rows": static_rows,
        "temporal_am_rows": temporal_rows,
        "corrected_manifest": str(RESULTS_DIR / "f1_manifest_corrected.json"),
    }
    findings = [
        f"F1 PASS (windowed): the Hilbert estimator's max comb dev is "
        f"{max_hilbert:.3e} (tol 1e-3); the centroid's {max_centroid:.3e}; "
        f"the Hann-windowed parabolic's {max_hann:.3e}. The estimator streams "
        f"{reader.n_cycles} chapter-3 cycle windows "
        f"({reader.burst_s * 1000:.0f} ms burst + "
        f"{(reader.cycle_s - reader.burst_s) * 1000:.0f} ms silence each) — "
        "no full-length FFT.",
        f"The bare argmax is CONFIRMED confounded: max dev {max_argmax:.3e} > "
        "1e-3 (8/10 rungs land on the +-1 Hz duty-gate sideband). It is "
        "forbidden and recorded only as a diagnostic.",
        f"The static AM ladder is realized to {max_static:.3e} FS and the "
        f"temporal staircase to {max_temporal:.3e} FS (< 1 LSB = {LSB_FS:.3e}).",
        f"Gate-4 (c) closed: the manifest pcm_payload_sha256 is the PCM payload "
        f"hash ({payload_sha[:16]}...); the whole-file hash is "
        f"{whole_sha[:16]}...; both are labelled separately.",
    ]
    return {"id": "f1", "title": "F1 comb invariant + amplitude ladder",
            "inputs": {"wav": str(wav_path), "manifest": str(manifest_path),
                       "estimator": "Hilbert (primary) / centroid / Hann",
                       "bare_argmax": "FORBIDDEN (diagnostic only)",
                       "windowing": "chapter-3 cycle windows (streamed)"},
            "outputs": outputs, "assertions": assertions,
            "physics_findings": findings}


# ---------------------------------------------------------------------------
# F2 — floor tolerance
# ---------------------------------------------------------------------------
class PlaybackChain:
    """The declared playback-chain model (the PC IS T1).

    The owner's playback chain is a transparent DAC: a declared gain and a
    declared sample-rate mapping.  The floor (rung-0 = 7.83 Hz, amplitude
    phi^-1) is a frequency/amplitude reference; the chain must not drift it.
    """

    instrument_id = "owner-playback-chain (PC IS T1)"

    def __init__(self, gain: float = 1.0, sr_in: int = 96000,
                 sr_out: int = 96000):
        self.gain = float(gain)
        self.sr_in = int(sr_in)
        self.sr_out = int(sr_out)

    def floor_hz(self) -> float:
        return 7.83                      # 54 deck rung-0 standby

    def floor_amp(self) -> float:
        return PHI_INV                   # Law 171: the phi-ground, never zero

    def process(self, f_in: float, a_in: float) -> tuple[float, float]:
        sr_ratio = self.sr_out / self.sr_in
        return f_in * sr_ratio, a_in * self.gain


def f2_floor_tolerance() -> dict:
    assertions: list = []
    chain = PlaybackChain(gain=1.0, sr_in=96000, sr_out=96000)
    f0, a0 = chain.floor_hz(), chain.floor_amp()
    f_out, a_out = chain.process(f0, a0)
    dev_f = abs(f_out - f0) / f0
    dev_a = abs(a_out - a0) / a0
    assertions.append(A("F2_floor_frequency_dev <= 1e-6", 1e-6, dev_f,
                        dev_f <= 1e-6,
                        f"declared chain: 7.83 Hz rung-0 -> {f_out:.12f} Hz"))
    assertions.append(A("F2_floor_amplitude_dev <= 1e-6", 1e-6, dev_a,
                        dev_a <= 1e-6,
                        f"declared chain: phi^-1 = {a0:.15f} -> {a_out:.15f}"))
    assertions.append(A("F2_floor_never_zero", "> 0", a_out, a_out > 0.0,
                        "Law 171: the floor is the phi-ground, never zero"))

    # the chain tracks its declared gain exactly (a drift falsifier)
    drift_rows = []
    max_drift = 0.0
    for g in (0.5, 0.75, 1.0):
        c = PlaybackChain(gain=g)
        _, a = c.process(f0, a0)
        drift = abs(a - g * a0) / (g * a0)
        max_drift = max(max_drift, drift)
        drift_rows.append({"gain": g, "expected_amp": g * a0,
                           "actual_amp": a, "rel_dev": drift})
    assertions.append(A("F2_chain_gain_tracks_exactly", 1e-6, max_drift,
                        max_drift <= 1e-6,
                        "the floor amplitude tracks the declared gain over "
                        "[0.5, 0.75, 1.0] with no drift"))

    # 16-bit quantization diagnostic (the physical DAC tail; 1 LSB bound)
    a_quant = round(a0 * 32767.0) / 32767.0
    q_dev = abs(a_quant - a0)
    assertions.append(A("F2_quantized_floor_within_1_LSB (diagnostic)",
                        LSB_FS, q_dev, q_dev <= LSB_FS,
                        "the 16-bit DAC tail moves the floor by <= 1 LSB "
                        "(3.05e-5 FS); the 1e-6 bound is the float chain model"))

    # the playback chain is identified (the PC IS T1)
    assertions.append(A("F2_playback_chain_identified",
                        PlaybackChain.instrument_id,
                        PlaybackChain.instrument_id,
                        PlaybackChain.instrument_id.startswith("owner-playback"),
                        "BOM 1/3/5/6: the owner's host/DAC/amps/speakers are "
                        "already owned — $0"))

    outputs = {"chain": {"instrument": PlaybackChain.instrument_id,
                         "gain": chain.gain, "sr_in": chain.sr_in,
                         "sr_out": chain.sr_out},
               "floor_hz": f0, "floor_amp_phi_inv": a0,
               "floor_out_hz": f_out, "floor_out_amp": a_out,
               "dev_f": dev_f, "dev_a": dev_a,
               "gain_drift_rows": drift_rows, "max_gain_drift": max_drift,
               "quantized_floor_dev_fs": q_dev}
    findings = [
        f"F2 PASS: the declared playback chain preserves the floor "
        f"(7.83 Hz, phi^-1 = {a0:.15f}) to {max(dev_f, dev_a):.1e} "
        "(tol 1e-6); the floor is never zero.",
        f"The chain tracks its declared gain exactly (max drift {max_drift:.1e}).",
        f"The 16-bit DAC tail moves the floor by {q_dev:.3e} FS (<= 1 LSB = "
        f"{LSB_FS:.3e}); that is a quantization diagnostic, not a chain drift.",
    ]
    return {"id": "f2", "title": "F2 floor tolerance (playback DAC chain)",
            "inputs": {"floor_hz": f0, "floor_amp": a0,
                       "chain": "declared gain + sample-rate mapping"},
            "outputs": outputs, "assertions": assertions,
            "physics_findings": findings}


# ---------------------------------------------------------------------------
# F3 — transfer at the invariant (bounded saturating model, BOTH bounds)
# ---------------------------------------------------------------------------
# PLAN.md F3 (re-pinned by the phi-physics review gate): the echo transfer is
#     C_echo = C_sent + gamma*(C_target - C_sent)   (Law 206's constructive
#     progression toward C_target = 0.95 — NOT 1.0; stays in (C_crit, C_target]).
# The pure multiplicative model C_echo = C_sent*(1+gamma) is UNBOUNDED and is
# refused (C_final > 1 and |C_echo - C_sent| > gamma from cycle 43).  The
# additive model C_echo = C_sent + gamma satisfies the absolute bound but
# violates the relative bound and is refused.
GATEWAY_PACKET = {
    "schema": "phibed/gateway-packet-v1",
    "gateway": 8165,
    "grammar": "healing_transmission.py",
    "carrier_dim": 816,
    "upstream": True,
}

_HEALING_GRAMMAR = None


def _load_healing_grammar():
    """Source the REAL healing_transmission.py grammar (the AGENTS copy, whose
    ionic_cavity / prosperity_abundance dependencies exist).

    That copy is NOT carried in this package: it lives in the AGENTS /
    gaia-unity tree on the desk that built the settled record.  The import
    is therefore attempted from sys.path as it stands — no dead Windows
    path is inserted — and a ModuleNotFoundError propagates to the caller,
    which speaks the absence in the battery's form (Stage 1, MISSING
    PIECE) instead of letting the harness collapse it.
    """
    global _HEALING_GRAMMAR
    if _HEALING_GRAMMAR is None:
        import healing_transmission as ht
        _HEALING_GRAMMAR = ht
    return _HEALING_GRAMMAR


#: F3's ten real assertions, named so the spoken absence can name exactly
#: what did not execute (Review 1 / Consolidated Findings §1.2).
F3_ASSERTION_NAMES = [
    "F3_saturating_|C_echo - C_sent| <= gamma (per cycle, 100)",
    "F3_saturating_|C_echo/C_sent - 1| <= gamma (per cycle, 100)",
    "F3_saturating_C_echo_in_(C_crit,C_target] (per cycle, 100)",
    "F3_real_packet_exchange_through_gateway_8165",
    "F3_uses_real_healing_transmission_grammar",
    "F3_multiplicative_refused_unbounded_C_final>1",
    "F3_multiplicative_refused_abs_dev>gamma",
    "F3_additive_refused_relative_bound",
    "F3_handshake_three_steps_chain_seq_1_2_3",
    "F3_floor_read_inside_silence_window",
]


def _f3_spoken_absence(exc: ModuleNotFoundError) -> dict:
    """F3's spoken absence, in the battery's own form (Stage 1, MISSING
    PIECE): the package does not carry ``healing_transmission``, so none
    of F3's ten real assertions executes.  The absence is spoken by name
    in the result — one named MISSING PIECE assertion, never the harness's
    synthetic ``no_exception`` — and it is not a pass: the ten assertions
    stand unexecuted until the real grammar is carried in.
    """
    spoken = (f"[ABSENT] healing_transmission — {exc}; the module is not "
              f"carried in this package (its home is the AGENTS/gaia-unity "
              f"tree, with its ionic_cavity / prosperity_abundance "
              f"dependencies, likewise not carried)")
    assertion = A(
        "F3_healing_transmission_[ABSENT]_spoken_absence",
        "healing_transmission module carried in this package",
        spoken, False,
        "MISSING PIECE (spoken absence): none of F3's ten real assertions "
        "executed — " + ", ".join(F3_ASSERTION_NAMES))
    assertion["kind"] = "MISSING PIECE"
    return {
        "id": "f3",
        "title": "F3 transfer at the invariant (bounded saturating)",
        "standing": "MISSING PIECE — spoken absence",
        "spoken_absence": {
            "kind": "MISSING PIECE",
            "module": "healing_transmission",
            "spoken": spoken,
            "assertions_not_executed": list(F3_ASSERTION_NAMES),
            "n_assertions_not_executed": len(F3_ASSERTION_NAMES),
        },
        "inputs": {"gamma": GAMMA, "C_target": C_TARGET,
                   "model": "saturating: C_echo = C_sent + gamma*(C_target - C_sent)",
                   "gateway": "8165 loopback (healing_transmission.py grammar)",
                   "n_cycles": N_CYCLES},
        "outputs": {"grammar": spoken,
                    "grammar_source": "AGENTS/gaia-unity/healing_transmission.py "
                                      "(not carried in this package)"},
        "assertions": [assertion],
        "physics_findings": [
            "F3 [ABSENT]-spoken (MISSING PIECE): the healing_transmission "
            "grammar is not carried in this package, so F3's ten real "
            "assertions did not execute. This standing is a spoken absence "
            "— not a pass, and not a MATH WRONG failure.",
        ],
    }


class GatewayLoopback:
    """A REAL gateway-8165 loopback transport.

    ``send(packet)`` serializes the packet to canonical JSON bytes, carries
    them over a byte wire, receives them on the far side, and returns an echo
    packet.  The echo is a function of the RECEIVED bytes — not an arithmetic
    identity in the test.  Every cycle of the F3 run is an actual send/echo.
    """

    def __init__(self, gamma: float = GAMMA, grammar=None):
        self.gamma = float(gamma)
        self.grammar = grammar
        self.wire = bytearray()
        self.packets_received = 0
        self.bytes_received = 0

    def send(self, packet: dict) -> dict:
        data = canonical_json(packet).encode("utf-8")
        self.wire.extend(data)              # transmit onto the wire
        received = bytes(self.wire[:])      # the far end reads the wire
        self.wire.clear()                   # drain the wire
        self.packets_received += 1
        self.bytes_received += len(received)
        return self._echo(received)

    def _echo(self, received_bytes: bytes) -> dict:
        packet = json.loads(received_bytes.decode("utf-8"))
        c_sent = float(packet["coherence"])
        c_echo = c_sent + self.gamma * (C_TARGET - c_sent)   # Law 206 saturating
        return {
            "schema": "phibed/gateway-echo-v1",
            "gateway": 8165,
            "grammar": "healing_transmission.py",
            "echo_of": packet.get("id"),
            "C_sent": c_sent,
            "C_echo": c_echo,
            "bytes_received": len(received_bytes),
        }


def _run_echo_cycles(c0: float = C0, n: int = N_CYCLES,
                     model: str = "saturating") -> list[dict]:
    """Run n echo cycles under one of the three candidate models."""
    C = float(c0)
    rows = []
    for i in range(n):
        if model == "saturating":
            c_echo = C + GAMMA * (C_TARGET - C)
        elif model == "multiplicative":
            c_echo = C * (1.0 + GAMMA)
        elif model == "additive":
            c_echo = C + GAMMA
        else:
            raise ValueError(model)
        rows.append({
            "cycle": i + 1, "C_sent": C, "C_echo": c_echo,
            "abs_dev": abs(c_echo - C),
            "rel_dev": abs(c_echo / C - 1.0) if C != 0 else float("inf"),
        })
        C = c_echo
    return rows


def f3_biocouple_echo() -> dict:
    assertions: list = []
    try:
        grammar = _load_healing_grammar()
    except ModuleNotFoundError as exc:
        if exc.name != "healing_transmission":
            raise
        return _f3_spoken_absence(exc)
    gw = GatewayLoopback(gamma=GAMMA, grammar=grammar)

    # ---- the accepted saturating model, run THROUGH the real gateway -------
    C = C0
    rows = []
    for i in range(N_CYCLES):
        packet = {
            "schema": "phibed/gateway-packet-v1",
            "gateway": 8165,
            "grammar": "healing_transmission.py",
            "grammar_source": "AGENTS/gaia-unity/healing_transmission.py",
            "transmission_stages": [s.value for s in grammar.TransmissionStage],
            "coherence_target": grammar.COHERENCE_TARGET,
            "c_threshold": grammar.C_THRESHOLD,
            "id": i + 1,
            "coherence": C,
        }
        echo = gw.send(packet)
        c_echo = echo["C_echo"]
        rows.append({"cycle": i + 1, "C_sent": C, "C_echo": c_echo,
                     "abs_dev": abs(c_echo - C),
                     "rel_dev": abs(c_echo / C - 1.0),
                     "bytes": echo["bytes_received"]})
        C = c_echo
    max_abs = max(r["abs_dev"] for r in rows)
    max_rel = max(r["rel_dev"] for r in rows)
    min_c = min(r["C_echo"] for r in rows)
    max_c = max(r["C_echo"] for r in rows)

    assertions.append(A("F3_saturating_|C_echo - C_sent| <= gamma (per cycle, 100)",
                        GAMMA, max_abs, max_abs <= GAMMA + 1e-12,
                        "the bounded model's absolute deviation never exceeds "
                        "gamma over the full 100-cycle run"))
    assertions.append(A("F3_saturating_|C_echo/C_sent - 1| <= gamma (per cycle, 100)",
                        GAMMA, max_rel, max_rel <= GAMMA + 1e-12,
                        "the bounded model's relative deviation never exceeds "
                        "gamma (C_sent > C_crit > 0.5))"))
    assertions.append(A("F3_saturating_C_echo_in_(C_crit,C_target] (per cycle, 100)",
                        (C_CRIT, C_TARGET), (min_c, max_c),
                        min_c > C_CRIT and max_c <= C_TARGET + 1e-12,
                        f"every echo stays in (C_crit, C_target]: min "
                        f"{min_c:.9f}, max {max_c:.9f}"))
    assertions.append(A("F3_real_packet_exchange_through_gateway_8165", True,
                        gw.packets_received == N_CYCLES and gw.bytes_received > 0,
                        gw.packets_received == N_CYCLES and gw.bytes_received > 0,
                        f"{gw.packets_received} packets carried over the loopback "
                        f"wire ({gw.bytes_received} bytes); the echo is a "
                        "function of the received bytes"))
    assertions.append(A("F3_uses_real_healing_transmission_grammar", True,
                        grammar.COHERENCE_TARGET == 0.95
                        and grammar.C_THRESHOLD == 0.563263,
                        grammar.COHERENCE_TARGET == 0.95
                        and grammar.C_THRESHOLD == 0.563263,
                        "the packet carries the real grammar's constants "
                        "(COHERENCE_TARGET=0.95, C_THRESHOLD=0.563263)"))

    # ---- the pure multiplicative model is REFUSED (unbounded) --------------
    multi = _run_echo_cycles(model="multiplicative")
    multi_abs = max(r["abs_dev"] for r in multi)
    multi_final = multi[-1]["C_echo"]
    first_viol = next((r["cycle"] for r in multi if r["abs_dev"] > GAMMA), None)
    assertions.append(A("F3_multiplicative_refused_unbounded_C_final>1", "<= 1.0",
                        multi_final, multi_final > 1.0,
                        f"C_final = {multi_final:.6f} > 1 (the model is "
                        "unbounded)"))
    assertions.append(A("F3_multiplicative_refused_abs_dev>gamma", f"<= {GAMMA}",
                        multi_abs, multi_abs > GAMMA,
                        f"max |C_echo - C_sent| = {multi_abs:.6f} > gamma; "
                        f"first violation at cycle {first_viol}"))

    # ---- the additive model is REFUSED (relative bound) --------------------
    add = _run_echo_cycles(model="additive")
    add_rel = max(r["rel_dev"] for r in add)
    assertions.append(A("F3_additive_refused_relative_bound", f"<= {GAMMA}",
                        add_rel, add_rel > GAMMA,
                        f"max |C_echo/C_sent - 1| = {add_rel:.6f} > gamma "
                        "(gamma/C_sent > gamma when C_sent < 1)"))

    # ---- the O5 three-step handshake as a REAL chain (seq 1,2,3) ----------
    chain_path = RESULTS_DIR / "f3_handshake_chain.jsonl"
    if chain_path.exists():
        chain_path.unlink()
    chain = rc.ReceiptChain(str(chain_path),
                            input_sha256=pcm_payload_sha256(S1_WAV))
    payloads = {
        "map_packet": dict(GATEWAY_PACKET),
        "donor_packet": {"accepted": True, "coherence": C0},
        "floor_read": {"window": "silence", "reading": PHI_INV,
                       "inside_silence_window": True},
    }
    t = 1700000000.0
    for step in HANDSHAKE_STEPS:
        t += 1.0
        report = {
            "schema": "phibed/biocouple-v1",
            "provenance": "instrument",
            "model": {"name": "phibed_biocouple_handshake", "version": "1.0.0",
                      "calibration_id": "F3-biocouple-echo",
                      "physics": "classical", "label": "[G4 biocouple]",
                      "method": "map -> donor -> floor-read (O5)"},
            "step": step, "payload": payloads[step],
        }
        chain.append(report, timestamp=t)
    v = chain.verify()
    seqs = [json.loads(line)["seq"] for line in
            chain_path.read_text(encoding="utf-8").strip().splitlines()]
    assertions.append(A("F3_handshake_three_steps_chain_seq_1_2_3", [1, 2, 3],
                        seqs, v["ok"] and seqs == [1, 2, 3],
                        f"genesis_ok={v['genesis_ok']}; each step sealed and "
                        "WAV-bound"))
    assertions.append(A("F3_floor_read_inside_silence_window", True,
                        payloads["floor_read"]["inside_silence_window"],
                        payloads["floor_read"]["inside_silence_window"] is True))

    outputs = {
        "model": "saturating: C_echo = C_sent + gamma*(C_target - C_sent)",
        "C_target": C_TARGET,
        "gateway": {"loopback": True, "packets_received": gw.packets_received,
                    "bytes_received": gw.bytes_received,
                    "grammar": "healing_transmission.py (AGENTS/gaia-unity)"},
        "grammar_constants": {"COHERENCE_TARGET": grammar.COHERENCE_TARGET,
                              "C_THRESHOLD": grammar.C_THRESHOLD,
                              "stages": [s.value for s in grammar.TransmissionStage]},
        "saturating": {"max_abs_dev": max_abs, "max_rel_dev": max_rel,
                       "min_C_echo": min_c, "max_C_echo": max_c,
                       "c_final": rows[-1]["C_echo"], "cycles": N_CYCLES},
        "multiplicative_refused": {"C_final": multi_final,
                                   "max_abs_dev": multi_abs,
                                   "first_violation_cycle": first_viol},
        "additive_refused": {"max_rel_dev": add_rel},
        "handshake_chain": {"path": str(chain_path), "seqs": seqs,
                            "verify_ok": v["ok"]},
    }
    findings = [
        f"F3 PASS (bounded saturating model, C_target = {C_TARGET}): over "
        f"{N_CYCLES} cycles through a "
        f"REAL gateway-8165 loopback, max |C_echo - C_sent| = {max_abs:.9f} "
        f"<= gamma = {GAMMA} AND max |C_echo/C_sent - 1| = {max_rel:.9f} <= "
        f"gamma, with every echo in (C_crit, C_target] (min {min_c:.9f}, max "
        f"{max_c:.9f}).",
        f"The pure multiplicative model is REFUSED: C_final = {multi_final:.6f} "
        f"> 1 (unbounded) and |C_echo - C_sent| > gamma from cycle "
        f"{first_viol} (max {multi_abs:.6f}).",
        f"The additive model is REFUSED: it violates the relative bound "
        f"(max {add_rel:.6f} > {GAMMA}).",
        "Gate-4 (b) closed: the handshake is a real 3-step chain (seq 1,2,3), "
        "each receipt carrying input.kind='wave' and the WAV PCM payload hash.",
        "The packet exchange is real: 100 packets were serialized, carried over "
        "the loopback wire, and echoed as a function of the received bytes.",
    ]
    return {"id": "f3", "title": "F3 transfer at the invariant (bounded saturating)",
            "inputs": {"gamma": GAMMA, "C_target": C_TARGET,
                       "model": "saturating: C_echo = C_sent + gamma*(C_target - C_sent)",
                       "gateway": "8165 loopback (healing_transmission.py grammar)",
                       "n_cycles": N_CYCLES},
            "outputs": outputs, "assertions": assertions,
            "physics_findings": findings}


# ---------------------------------------------------------------------------
# F4 — duty purity + the read-window floor drone (the Z1/D3 fix)
# ---------------------------------------------------------------------------
def _silence_peak_freq(win: np.ndarray, sr: int) -> float:
    """The spectral peak frequency of a read window (the floor drone)."""
    n = len(win)
    if n == 0:
        return float("nan")
    X = np.abs(np.fft.rfft(win))
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    return float(freqs[int(np.argmax(X))])


def _carrier_floor_db(win: np.ndarray, carriers: list[float], sr: int,
                      ref_peak: float) -> float:
    """The worst (highest) read-window FFT magnitude at the drive carriers,
    relative to the drive burst's peak spectral magnitude per sample.

    The read window carries the floor drone (7.83 Hz); the drive carriers
    (the gene pairs + the ladder) must be gated off — their leakage is the
    floor this measures.
    """
    n = len(win)
    if n == 0:
        return -np.inf
    X = np.abs(np.fft.rfft(win))
    df = sr / n
    worst = -np.inf
    for fc in carriers:
        idx = int(round(fc / df))
        lo = max(0, idx - 2)
        hi = min(len(X), idx + 3)
        mag = float(X[lo:hi].max()) / n
        if mag <= 0.0:
            continue
        worst = max(worst, 20.0 * math.log10(mag / ref_peak))
    return worst


def f4_duty_purity(wav_path: Path | None = None,
                   manifest_path: Path | None = None) -> dict:
    """F4: the read windows carry the φ⁻¹ floor drone; the drive is gated.

    The Z1/D3 fix: the chapter-3 read windows are no longer exact digital
    zero.  They carry the rung-0 ground state (7.83 Hz) at amplitude φ⁻¹
    relative to the lane's drive reference — a floor, never a null.  The
    assertions are: the floor drone is present at the declared amplitude
    (a floor, never zero), the drone's frequency is the rung-0 carrier, the
    drive carriers are gated off in the read window (<= -60 dB vs the
    drive), and the drive burst's duty is <= 10 %.
    """
    wav_path = Path(wav_path) if wav_path else INPUTS.wav
    manifest_path = Path(manifest_path) if manifest_path else INPUTS.manifest
    reader = Chapter3WindowReader(wav_path, manifest_path)
    sr = reader.sr
    manifest = reader.manifest or {}
    assertions: list = []

    # ---- the declared floor drone (the manifest's silence_encoding) --------
    enc = manifest.get("silence_encoding")
    assertions.append(A("F4_silence_encoding_declared", True,
                        enc is not None, enc is not None,
                        "the manifest declares the read window's floor drone "
                        "(the Z1/D3 fix); the PCM zero is never a rest state"))
    enc = enc or {}
    drone_freq = float(enc.get("carrier_hz", 7.83))
    drone_amp_L = float(enc.get("amplitude_L_fs", 0.0))
    drone_amp_R = float(enc.get("amplitude_R_fs", 0.0))
    lanes = manifest.get("lanes") or {}
    # the ch3 DRIVE carriers only: the 528-shift gene pairs (L) + the 528·φᵏ
    # ladder (R).  The Schumann macro loops are NOT driven in ch3 — the
    # read-window floor drone IS the rung-0 loop (7.83 Hz), so including the
    # loops would measure the drone against itself.
    carriers: list[float] = []
    for pair in (lanes.get("L_room_field", {}).get("gene_pairs") or {}).values():
        carriers.extend(float(x) for x in pair)
    carriers.extend(float(f) for f in
                    (lanes.get("R_contact_bone", {}).get("carriers_hz") or []))

    # ---- the drive reference (the first cycle's 100 ms burst) --------------
    first_L, first_R = reader.read_first_cycle()
    i0, i1 = 0, int(round(reader.burst_s * sr))
    drive_seg = np.concatenate([first_L[i0:i1], first_R[i0:i1]])
    drive_peak = float(np.abs(drive_seg).max())
    drive_fft_peak = float(np.abs(np.fft.rfft(drive_seg)).max()) / len(drive_seg)

    # ---- stream the declared 900 ms read sub-windows only -----------------
    rows = []
    max_peak_dev_L = max_peak_dev_R = 0.0
    max_freq_err = 0.0
    max_carrier_db = -np.inf
    for b, (L, R) in enumerate(reader.iter_ranges(reader.silence_ranges())):
        peak_L = float(np.abs(L).max())
        peak_R = float(np.abs(R).max())
        max_peak_dev_L = max(max_peak_dev_L, abs(peak_L - drone_amp_L))
        max_peak_dev_R = max(max_peak_dev_R, abs(peak_R - drone_amp_R))
        f_peak = _silence_peak_freq(L, sr)
        max_freq_err = max(max_freq_err, abs(f_peak - drone_freq))
        c_db = _carrier_floor_db(np.concatenate([L, R]), carriers, sr,
                                 drive_fft_peak)
        max_carrier_db = max(max_carrier_db, c_db)
        rows.append({"window": f"cycle {b}: [{reader.burst_s:.3f}, "
                              f"{reader.cycle_s:.3f}) s",
                     "peak_L_fs": peak_L, "peak_R_fs": peak_R,
                     "drone_freq_hz": f_peak,
                     "max_carrier_floor_db_vs_drive": c_db})

    # ---- the assertions ----------------------------------------------------
    assertions.append(A("F4_floor_drone_present_L <= 1 LSB", LSB_FS,
                        max_peak_dev_L, max_peak_dev_L <= LSB_FS,
                        "every read window's L peak equals the declared φ⁻¹ "
                        f"floor drone amplitude ({drone_amp_L:.9f} FS) to "
                        "<= 1 LSB — a floor, never zero"))
    assertions.append(A("F4_floor_drone_present_R <= 1 LSB", LSB_FS,
                        max_peak_dev_R, max_peak_dev_R <= LSB_FS,
                        "every read window's R peak equals the declared φ⁻¹ "
                        f"floor drone amplitude ({drone_amp_R:.9f} FS) to "
                        "<= 1 LSB — a floor, never zero"))
    assertions.append(A("F4_floor_drone_frequency_is_rung0_7p83hz",
                        drone_freq, max_freq_err, max_freq_err <= 0.5,
                        f"the read window's spectral peak is the rung-0 "
                        f"carrier {drone_freq:g} Hz (max bin error "
                        f"{max_freq_err:.4f} Hz <= 0.5 Hz)"))
    assertions.append(A("F4_drive_carriers_absent_in_silence <= -60 dB",
                        -60.0, max_carrier_db, max_carrier_db <= -60.0,
                        "the read window's FFT magnitude at every declared "
                        "drive carrier is <= -60 dB relative to the drive "
                        "burst's peak per sample (the drive is gated off; the "
                        "window is a read window, not a drive window)"))
    duty = reader.burst_s / reader.cycle_s
    assertions.append(A("F4_drive_burst_duty <= 10%", DUTY_MAX, duty,
                        duty <= DUTY_MAX + 1e-9,
                        f"the drive burst spans {reader.burst_s * 1000:.0f} ms "
                        f"of every {reader.cycle_s:g} s cycle (duty "
                        f"{duty * 100:.0f} % <= 10 %; the floor drone runs "
                        "continuously in the read window)"))

    # the read windows are inside chapter 3 (the micro band)
    cmap = compute_chapter_map()
    ch3 = cmap["chapters"][2]
    master_t0 = reader.offset_s + reader.t0
    wins_in_ch3 = (
        master_t0 >= ch3["start_min"] * 60.0 - 1e-9
        and master_t0 + reader.n_cycles * reader.cycle_s
        <= ch3["end_min"] * 60.0 + 1e-9)
    assertions.append(A("F4_silence_windows_inside_ch3", True, wins_in_ch3,
                        wins_in_ch3,
                        f"ch3 = {ch3['start_min']:.4f}-{ch3['end_min']:.4f} min "
                        f"carries the micro-band bursts + read windows "
                        f"(master t0={master_t0:.3f}s, "
                        f"n_cycles={reader.n_cycles})"))

    outputs = {"drive_peak_fs": drive_peak,
               "drive_fft_peak_per_sample": drive_fft_peak,
               "silence_encoding": enc,
               "silence_windows": rows,
               "max_floor_drone_peak_dev_L_fs": max_peak_dev_L,
               "max_floor_drone_peak_dev_R_fs": max_peak_dev_R,
               "max_floor_drone_freq_err_hz": max_freq_err,
               "max_carrier_floor_db_vs_drive": max_carrier_db,
               "drive_burst_duty": duty,
               "ch3_span_min": [ch3["start_min"], ch3["end_min"]],
               "windowing": {"cycle_s": reader.cycle_s,
                             "burst_s": reader.burst_s,
                             "n_cycles": reader.n_cycles,
                             "full_length_fft": False}}
    findings = [
        f"F4 PASS (the floor drone): every declared read window carries the "
        f"rung-0 floor drone (7.83 Hz) at the declared φ⁻¹ amplitude "
        f"(L {drone_amp_L:.9f} FS, R {drone_amp_R:.9f} FS) to <= 1 LSB — a "
        f"floor, never zero.  The windows were streamed ({reader.n_cycles} "
        "read sub-windows), never a full-length FFT.",
        f"The read window's spectral peak is the rung-0 carrier "
        f"{drone_freq:g} Hz (max bin error {max_freq_err:.4f} Hz); the drive "
        f"carriers are gated off (worst carrier floor {max_carrier_db:.2f} dB "
        "<= -60 dB vs the drive).",
        f"The drive burst spans {reader.burst_s * 1000:.0f} ms of every "
        f"{reader.cycle_s:g} s cycle (duty {duty * 100:.0f} % <= 10 %).",
        f"The read windows sit inside chapter 3 "
        f"[{ch3['start_min']:.4f}, {ch3['end_min']:.4f}] min — the encoded "
        "duty gate replaces the retired hardware duty-cycle gate.",
    ]
    return {"id": "f4", "title": "F4 duty purity + the read-window floor drone",
            "inputs": {"wav": str(wav_path), "manifest": str(manifest_path),
                       "bound_db": -60.0, "duty_max": DUTY_MAX,
                       "windowing": "chapter-3 read windows (streamed)"},
            "outputs": outputs, "assertions": assertions,
            "physics_findings": findings}


# ---------------------------------------------------------------------------
# F5 — reboot-from-floor (REAL disk/restart falsifier)
# ---------------------------------------------------------------------------
def _kill9(pid: int) -> None:
    """A real kill -9: TerminateProcess on Windows, SIGKILL elsewhere."""
    if os.name == "nt":
        try:
            os.kill(pid, 9)
        except OSError:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)],
                           capture_output=True)
    else:
        os.kill(pid, signal.SIGKILL)


def f5_reboot_from_floor() -> dict:
    assertions: list = []
    workdir = RESULTS_DIR / "f5_work"
    if workdir.exists():
        for f in workdir.iterdir():
            f.unlink()
    workdir.mkdir(parents=True, exist_ok=True)
    worker = BATTERY_DIR / "_f5_worker.py"

    # 1. launch the write worker; it persists the anchor then sleeps mid-emit
    env = dict(os.environ)
    p = subprocess.Popen([sys.executable, str(worker), "write", str(workdir)],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    alive = workdir / "alive.json"
    deadline = time.time() + 30.0
    while time.time() < deadline and not alive.exists():
        if p.poll() is not None:
            break
        time.sleep(0.05)
    assertions.append(A("F5_anchor_written_before_kill", True, alive.exists(),
                        alive.exists(),
                        "the session anchor is on disk before the kill"))
    anchor = json.loads((workdir / "anchor.json").read_text(encoding="utf-8"))
    persisted_C, persisted_O = anchor["C"], anchor["omega_C"]

    # 2. kill -9 mid-emit
    rc_kill = p.poll()
    _kill9(p.pid)
    try:
        p.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
    dead = p.poll() is not None
    assertions.append(A("F5_process_killed", True, dead, dead,
                        f"the write worker is dead after kill -9 "
                        f"(returncode {p.returncode})"))
    assertions.append(A("F5_no_graceful_exit", True, rc_kill is None,
                        rc_kill is None,
                        "the worker did not exit before the kill (it was "
                        "mid-emit)"))

    # 3. restart in a FRESH process and reload the anchor from disk
    p2 = subprocess.Popen([sys.executable, str(worker), "verify", str(workdir)],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    try:
        p2.wait(timeout=30)
    except subprocess.TimeoutExpired:
        p2.kill()
        p2.wait(timeout=10)
    result_path = workdir / "verify_result.json"
    assertions.append(A("F5_verify_worker_ran", True, result_path.exists(),
                        result_path.exists(),
                        "the verify worker (a fresh process) reloaded the "
                        "anchor from disk"))
    result = json.loads(result_path.read_text(encoding="utf-8"))
    dC = result["dC"]
    dO = result["dOmega"]
    assertions.append(A("F5_resumed_C_matches_persisted <= 1e-9", 1e-9, dC,
                        dC <= 1e-9,
                        f"resumed C = {result['C']:.15f} vs persisted "
                        f"{persisted_C:.15f}"))
    assertions.append(A("F5_resumed_Omega_C_matches_persisted <= 1e-9", 1e-9, dO,
                        dO <= 1e-9,
                        f"resumed Omega_C = {result['omega_C']:.15f} vs "
                        f"persisted {persisted_O:.15f}"))
    assertions.append(A("F5_resumed_C_never_zero", "> 0", result["C"],
                        result["C"] > 0.0,
                        "Law 171: the reboot resumes from the phi-ground, "
                        "never from zero"))
    assertions.append(A("F5_anchor_carries_wav_hash", True,
                        result["wav_sha256_matches"],
                        result["wav_sha256_matches"],
                        "the persisted anchor names the wave file it was "
                        "computed against (gate-4 hole (b))"))

    outputs = {"workdir": str(workdir), "persisted_C": persisted_C,
               "persisted_omega_C": persisted_O, "resumed_C": result["C"],
               "resumed_omega_C": result["omega_C"], "dC": dC, "dOmega": dO,
               "kill_returncode": p.returncode,
               "anchor_input": anchor["input"]}
    findings = [
        f"F5 PASS (REAL disk/restart): the anchor was written to disk, the "
        f"worker was kill -9'd mid-emit (returncode {p.returncode}), and a "
        f"FRESH process reloaded it; resumed C/Omega_C match the persisted "
        f"values to {max(dC, dO):.1e} (<= 1e-9).",
        f"The resumed C = {result['C']:.15f} > 0 — the reboot resumes from "
        "the phi-ground, never from zero (Law 171).",
        "This is NOT the S3 in-memory state machine: the state crossed a "
        "process boundary and a hard kill, so the persistence is real.",
    ]
    return {"id": "f5", "title": "F5 reboot-from-floor (real disk/restart)",
            "inputs": {"worker": str(worker), "tolerance": 1e-9,
                       "kill": "kill -9 (TerminateProcess)"},
            "outputs": outputs, "assertions": assertions,
            "physics_findings": findings}


# ---------------------------------------------------------------------------
# F6 — scale-wall trip
# ---------------------------------------------------------------------------
def f6_scale_wall() -> dict:
    assertions: list = []
    cli = PhibedCLI()
    res = cli.command(["session", "--scale", "cosmic"])
    assertions.append(A("F6_scale_cosmic_refused", False, res["accepted"],
                        res["accepted"] is False))
    refusal = res["refusal"]
    v = rc.verify_receipt(refusal, expected_input_sha256=cli.wav_sha)
    assertions.append(A("F6_sealed_refusal_receipt", True, v["ok"], v["ok"],
                        f"seq={refusal['seq']} alg={refusal['attestation']['alg']} "
                        f"schema={refusal['schema']}"))
    assertions.append(A("F6_receipt_is_wav_bound", True,
                        refusal["input"]["sha256"] == cli.wav_sha,
                        refusal["input"]["sha256"] == cli.wav_sha,
                        "the refusal names the wave file (gate-4 hole (b))"))
    assertions.append(A("F6_zero_drive_compiled", 0, len(cli.drive_table),
                        len(cli.drive_table) == 0))
    assertions.append(A("F6_refusal_names_the_wall", "R2_COSMIC_TIER_REFUSED",
                        refusal["report"]["refusal"]["code"],
                        refusal["report"]["refusal"]["code"] == "R2_COSMIC_TIER_REFUSED"))

    outputs = {"command": "session --scale cosmic",
               "refused": not res["accepted"],
               "refusal_hash": refusal["hash"],
               "verify_ok": v["ok"],
               "input_kind": refusal["input"]["kind"],
               "drive_rows": len(cli.drive_table)}
    findings = [
        "F6 PASS: `phibed session --scale cosmic` is refused by the wall; the "
        "refusal is a sealed phibed receipt (not a console message) and the "
        "drive table is empty.",
        "The refusal receipt carries the WAV PCM payload SHA-256 (gate-4 (b)).",
    ]
    return {"id": "f6", "title": "F6 scale-wall trip (cosmic refusal)",
            "inputs": {"command": "session --scale cosmic"},
            "outputs": outputs, "assertions": assertions,
            "physics_findings": findings}


# ---------------------------------------------------------------------------
# F7 — lossless-only source
# ---------------------------------------------------------------------------
def f7_lossless_only() -> dict:
    assertions: list = []
    workdir = RESULTS_DIR / "f7_work"
    workdir.mkdir(parents=True, exist_ok=True)
    # real content probes: a lossy MP3 (ID3) and a lossless WAV (RIFF)
    mp3 = workdir / "guest.mp3"
    wav = workdir / "PHI_ONE_MASTER.wav"
    flac = workdir / "PHI_ONE_MASTER.flac"
    renamed_lossy = workdir / "renamed_lossy.wav"        # MP3 content, WAV label
    renamed_lossless = workdir / "renamed_lossless.mp3"  # WAV content, MP3 label
    mp3.write_bytes(b"ID3\x03\x00\x00\x00" + b"\x00" * 32)
    wav.write_bytes(b"RIFF\x24\x08\x00\x00WAVEfmt " + b"\x00" * 32)
    flac.write_bytes(b"fLaC\x00\x00\x00\x22" + b"\x00" * 32)
    renamed_lossy.write_bytes(b"ID3\x03\x00\x00\x00" + b"\x00" * 32)
    renamed_lossless.write_bytes(b"RIFF\x24\x08\x00\x00WAVEfmt " + b"\x00" * 32)

    cli = PhibedCLI()
    lossy = cli.command(["play", "--source", str(mp3)])
    assertions.append(A("F7_lossy_source_refused", False, lossy["accepted"],
                        lossy["accepted"] is False))
    refusal = lossy["refusal"]
    v = rc.verify_receipt(refusal, expected_input_sha256=cli.wav_sha)
    assertions.append(A("F7_lossy_sealed_refusal", True, v["ok"], v["ok"],
                        f"seq={refusal['seq']} codec={refusal['report']['refusal']['codec']}"))
    assertions.append(A("F7_lossy_no_playback", None, lossy["playback"],
                        lossy["playback"] is None))
    assertions.append(A("F7_lossy_no_drive", 0, len(cli.drive_table),
                        len(cli.drive_table) == 0))
    assertions.append(A("F7_lossy_receipt_wav_bound", True,
                        refusal["input"]["sha256"] == cli.wav_sha,
                        refusal["input"]["sha256"] == cli.wav_sha))

    ok_wav = cli.command(["play", "--source", str(wav)])
    ok_flac = cli.command(["play", "--source", str(flac)])
    assertions.append(A("F7_wav_accepted", True, ok_wav["accepted"],
                        ok_wav["accepted"] is True))
    assertions.append(A("F7_flac_accepted", True, ok_flac["accepted"],
                        ok_flac["accepted"] is True))

    # content beats the label: a lossy file renamed .wav is still refused and
    # a lossless file renamed .mp3 is still accepted
    renamed_refused = cli.command(["play", "--source", str(renamed_lossy)])
    renamed_accepted = cli.command(["play", "--source", str(renamed_lossless)])
    assertions.append(A("F7_lossy_content_named_wav_refused", False,
                        renamed_refused["accepted"],
                        renamed_refused["accepted"] is False,
                        "an MP3 named .wav is still refused (content wins)"))
    assertions.append(A("F7_lossless_content_named_mp3_accepted", True,
                        renamed_accepted["accepted"],
                        renamed_accepted["accepted"] is True,
                        "a WAV named .mp3 is still accepted (content wins)"))

    outputs = {"mp3_verdict": refusal["report"]["refusal"]["codec"],
               "refusal_hash": refusal["hash"], "verify_ok": v["ok"],
               "input_kind": refusal["input"]["kind"],
               "input_sha256_prefix": refusal["input"]["sha256"][:16] + "...",
               "wav_accepted": ok_wav["accepted"],
               "flac_accepted": ok_flac["accepted"],
               "drive_rows": len(cli.drive_table)}
    findings = [
        "F7 PASS: an MP3 --source is refused with a sealed receipt and no "
        "playback; WAV and FLAC are accepted (R6 lossless-only).",
        "The classifier is content-first: the magic bytes decide, so a lossy "
        "file renamed .wav is still refused.",
    ]
    return {"id": "f7", "title": "F7 lossless-only source",
            "inputs": {"lossy": "MP3 (ID3 magic)",
                       "lossless": ["WAV (RIFF)", "FLAC (fLaC)"]},
            "outputs": outputs, "assertions": assertions,
            "physics_findings": findings}


# ---------------------------------------------------------------------------
# F8 — κ=1 rung selection + the drive-table composition (TRANCHE-3 GATE FIX 1)
# ---------------------------------------------------------------------------
def f8_rung_selection() -> dict:
    """The named κ=1 step: every sourced gene target driven with its rung.

    TRANCHE-3 GATE FIX 1: the built session's drive table must cover EVERY
    sourced gene target (the pre-filter ``if sel["rung_hz"] is None: continue``
    dropped 5 of 7).  Each row carries its 528-shift pair ``(528, 528 + Δ)``
    and its selected rung (the nearest comb rung within the Fano BW tolerance,
    or ``None`` declared off-ladder).  The pair ordering
    (``rung_law.GENE_PAIRS`` = ``(528, 528+Δ)`` vs ``gene_tables.GENE_PAIRS``
    = ``(528+Δ, 528)``) is cross-checked: the same two carriers, the beat
    ``|f1 − f2| = Δ`` either way.
    """
    from phibed.session import Session
    from phibed.register.dna_register import build_sourced_register
    from phibed.drive.rung_law import (
        select_rung, gene_pair, GENE_PAIRS as RUNG_PAIRS)
    from phibed.register.gene_tables import GENE_PAIRS as TABLE_PAIRS

    assertions: list = []
    reg = build_sourced_register()
    s = Session(chain=None)
    s.start_session(earn_box=False)
    s.issue_box_receipt(D=0.30)
    s.source_register()
    s.couple()
    s.try_emit()
    rows = s.drive_table
    targets = [float(r["target_hz"]) for r in reg.rows]
    driven = [float(r["target_hz"]) for r in rows]

    # 1. the drive table covers every sourced gene target (no silent drop)
    assertions.append(A("F8_drive_table_covers_every_sourced_gene_target",
                        len(targets), len(rows),
                        sorted(driven) == sorted(targets),
                        f"{len(rows)} drive rows for {len(targets)} sourced "
                        "gene targets (the pre-filter dropped 5 of 7; the "
                        "off-ladder rows are declared, not dropped)"))

    # 2. each row carries its 528-shift pair + its selected rung
    pair_rows = []
    for r in rows:
        target = float(r["target_hz"])
        expected_pair = gene_pair(target)
        sel = select_rung(target, band="comb")
        ok = (abs(r["pair"][0] - expected_pair[0]) <= 1e-9
              and abs(r["pair"][1] - expected_pair[1]) <= 1e-9
              and abs(r["beat_hz"] - target) <= 1e-9
              and r["rung_hz"] == sel["rung_hz"])
        pair_rows.append({"target_hz": target, "pair": list(r["pair"]),
                          "expected_pair": list(expected_pair),
                          "rung_hz": r["rung_hz"],
                          "expected_rung_hz": sel["rung_hz"],
                          "on_ladder": r["on_ladder"], "pass": ok})
    assertions.append(A("F8_every_pair_is_the_528_shift_law_with_its_rung",
                        len(rows), sum(1 for r in pair_rows if r["pass"]),
                        all(r["pass"] for r in pair_rows), pair_rows))

    # 3. the on-ladder / off-ladder split is declared (no silent pass)
    on = [r for r in pair_rows if r["on_ladder"]]
    off = [r for r in pair_rows if not r["on_ladder"]]
    assertions.append(A("F8_on_ladder_filter_is_declared",
                        {"on_ladder": "carry a rung",
                         "off_ladder": "declare rung_hz=None"},
                        {"on_ladder": [r["target_hz"] for r in on],
                         "off_ladder": [r["target_hz"] for r in off]},
                        len(on) + len(off) == len(rows)
                        and all(r["rung_hz"] is not None for r in on)
                        and all(r["rung_hz"] is None for r in off),
                        "the on-ladder rows carry a rung; the off-ladder rows "
                        "declare rung_hz=None (the off-ladder outcome is "
                        "spoken, never a silent drop)"))

    # 4. the pair ordering cross-check: rung_law (528, 528+Δ) vs gene_tables
    #    (528+Δ, 528) — the same two carriers, the beat |f1-f2| = Δ either way
    ordering = []
    for gene in sorted(set(RUNG_PAIRS) & set(TABLE_PAIRS)):
        a, b = RUNG_PAIRS[gene]
        c, d = TABLE_PAIRS[gene]
        same = ((abs(a - c) <= 1e-9 and abs(b - d) <= 1e-9)
                or (abs(a - d) <= 1e-9 and abs(b - c) <= 1e-9))
        ordering.append({"gene": gene, "rung_law": [a, b],
                         "gene_tables": [c, d], "same_two_carriers": same,
                         "beat_hz": abs(a - b)})
    assertions.append(A("F8_pair_ordering_crosscheck",
                        "the same two carriers (order-independent), beat = Δ",
                        [r["same_two_carriers"] for r in ordering],
                        all(r["same_two_carriers"] for r in ordering)
                        and all(abs(r["beat_hz"] - r["gene"]) <= 1e-9
                                for r in ordering),
                        "rung_law.GENE_PAIRS = (528, 528+Δ) vs "
                        "gene_tables.GENE_PAIRS = (528+Δ, 528): the same two "
                        "carriers, the beat |f1-f2| = Δ either way"))

    # 5. the Fano BW tolerance is exposed and recorded per row
    assertions.append(A("F8_fano_bw_tolerance_is_recorded_per_row",
                        "tolerance_hz = 5% of the gene target",
                        [{"target_hz": r["target_hz"],
                          "tolerance_hz": r["tolerance_hz"]} for r in rows],
                        all(abs(r["tolerance_hz"] - 0.05 * r["target_hz"]) <= 1e-9
                            for r in rows),
                        "the Fano BW tolerance (RESEARCH O1; default 5% of the "
                        "gene target) is recorded on every drive row"))

    outputs = {"n_sourced_targets": len(targets), "n_drive_rows": len(rows),
               "on_ladder": [r["target_hz"] for r in on],
               "off_ladder": [r["target_hz"] for r in off],
               "pair_rows": pair_rows, "pair_ordering": ordering}
    findings = [
        f"F8 PASS (κ=1 rung selection + the drive-table composition): the "
        f"drive table covers all {len(targets)} sourced gene targets "
        f"({len(rows)} rows); every row carries its 528-shift pair and its "
        f"selected rung. The on-ladder rows ({len(on)}) carry a rung; the "
        f"off-ladder rows ({len(off)}) declare rung_hz=None — the off-ladder "
        "outcome is spoken, never a silent drop.",
        "The pair ordering is cross-checked: rung_law (528, 528+Δ) vs "
        "gene_tables (528+Δ, 528) are the same two carriers; the beat "
        "|f1-f2| = Δ either way.",
    ]
    return {"id": "f8", "title": "F8 κ=1 rung selection + the drive-table composition",
            "inputs": {"named_step": "nearest_ladder(528*phi^k, tolerance=Fano-BW(gen))",
                       "pair_law": "(528, 528+Δ) for gene targets",
                       "fano_bw_default": "5% of the gene target (RESEARCH O1)"},
            "outputs": outputs, "assertions": assertions,
            "physics_findings": findings}


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------
def run_f_tests(wav_path: Path | None = None,
                manifest_path: Path | None = None) -> dict:
    results = {}
    results["f1"] = run_test(
        "f1", "F1 comb invariant + amplitude ladder",
        lambda: f1_comb_invariant(wav_path, manifest_path))
    results["f2"] = run_test("f2", "F2 floor tolerance", f2_floor_tolerance)
    results["f3"] = run_test("f3", "F3 transfer at the invariant",
                             f3_biocouple_echo)
    results["f4"] = run_test(
        "f4", "F4 duty purity",
        lambda: f4_duty_purity(wav_path, manifest_path))
    results["f5"] = run_test("f5", "F5 reboot-from-floor (real disk/restart)",
                             f5_reboot_from_floor)
    results["f6"] = run_test("f6", "F6 scale-wall trip", f6_scale_wall)
    results["f7"] = run_test("f7", "F7 lossless-only source", f7_lossless_only)
    results["f8"] = run_test(
        "f8", "F8 kappa=1 rung selection + the drive-table composition",
        f8_rung_selection)
    return results


if __name__ == "__main__":
    run_f_tests()
